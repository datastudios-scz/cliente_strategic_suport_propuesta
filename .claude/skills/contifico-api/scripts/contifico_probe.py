#!/usr/bin/env python3
"""Sondeo de SOLO LECTURA de la API de Siigo Contífico.

Reglas de diseño
- Nunca imprime ni registra la API key. La lee de una variable de entorno
  (CONTIFICO_API_KEY por defecto; otra con --key-env). Nunca por argumento.
- Solo GET y OPTIONS. Una solicitud a la vez, con pausa entre llamadas y
  reintentos exponenciales ante 429/5xx/errores de red.
- Enmascara datos personales en la salida (usar --raw solo si es imprescindible).
- Solo biblioteca estándar (no requiere instalar paquetes).

Comandos
  endpoints   Métodos permitidos por endpoint en v1 y v2 (OPTIONS; no requiere key).
  check       Valida la key: v2 empresa/parametros/ y v1 registro/documento/ (1 registro).
  sample      Primera respuesta de una ruta: forma, campos, tipos y primeros registros.
  count       Recorre páginas y cuenta registros (con tope --max-pages).
  pagesize    Filas devueltas y latencia con distintos tamaños de página.

Ejemplos (desde la raíz del proyecto)
  python -I .claude/skills/contifico-api/scripts/contifico_probe.py endpoints
  python -I .claude/skills/contifico-api/scripts/contifico_probe.py check
  python -I .claude/skills/contifico-api/scripts/contifico_probe.py sample contabilidad/asiento/ \
      --version v2 --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026
"""
from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.contifico.com/sistema/api"
USER_AGENT = "contifico-probe/1.0 (solo-lectura)"
RETRY_STATUS = {429, 500, 502, 503, 504}
AUTH_DETAILS_V2 = {"EMPRESA NO ENCONTRADA", "AUTHORIZATION NO ENVIADO"}

# Claves cuyo valor se enmascara en la salida (datos personales o sensibles).
PII_KEYS = {
    "cedula", "ruc", "razon_social", "nombre_comercial", "email", "telefonos",
    "direccion", "placa", "sueldo", "numero_tarjeta", "bin_tarjeta", "nombre_tarjeta",
    "num_cuenta", "numero", "nombre_persona", "cedula_chofer", "nombre_chofer",
    "persona_identificacion", "vendedor_identificacion", "identificacion",
    "direccion_evento", "nombre_despachador",
}

ENDPOINTS = [
    ("v1", "contabilidad/asiento/"), ("v1", "contabilidad/cuenta-contable/"),
    ("v1", "contabilidad/centro-costo/"), ("v1", "registro/documento/"), ("v1", "documento/"),
    ("v1", "registro/transaccion/"), ("v1", "banco/cuenta/"), ("v1", "banco/movimiento/"),
    ("v1", "persona/"), ("v1", "producto/"), ("v1", "categoria/"), ("v1", "bodega/"),
    ("v1", "marca/"), ("v1", "variante/"), ("v1", "movimiento-inventario/"),
    ("v1", "inventario/guia/"), ("v1", "rrhh/rol-pago/"), ("v1", "caja/"),
    ("v2", "contabilidad/asiento/"), ("v2", "contabilidad/cuenta-contable/"),
    ("v2", "contabilidad/centro-costo/"), ("v2", "documento/"), ("v2", "banco/cuenta/"),
    ("v2", "banco/movimiento/"), ("v2", "persona/"), ("v2", "producto/"), ("v2", "categoria/"),
    ("v2", "bodega/"), ("v2", "marca/"), ("v2", "variante/"), ("v2", "unidad/"),
    ("v2", "movimiento-inventario/"), ("v2", "inventario/guia/"), ("v2", "empresa/parametros/"),
]

EXIT_OK, EXIT_AUTH, EXIT_HTTP, EXIT_NET = 0, 2, 3, 4


def eprint(*args: object) -> None:
    sys.stdout.flush()  # mantiene el orden entre stdout y stderr
    print(*args, file=sys.stderr, flush=True)


class NetError(Exception):
    """Fallo de red persistente tras los reintentos."""


class Client:
    def __init__(self, key: str | None, timeout: float, retries: int) -> None:
        self._key = key  # nunca se imprime
        self.timeout = timeout
        self.retries = retries
        self.ctx = ssl.create_default_context()

    def request(self, method: str, version: str, path: str,
                params: dict | None = None, auth: bool = True):
        """Devuelve (status, headers, payload, segundos)."""
        url = f"{BASE}/{version}/{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        if auth and self._key:
            headers["Authorization"] = self._key
        attempt = 0
        while True:
            attempt += 1
            req = urllib.request.Request(url, method=method, headers=headers)
            t0 = time.perf_counter()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout, context=self.ctx) as resp:
                    raw, status, hdrs = resp.read(), resp.status, resp.headers
            except urllib.error.HTTPError as e:
                raw = e.read() if e.fp else b""
                status, hdrs = e.code, e.headers
            except (urllib.error.URLError, OSError) as e:
                if attempt <= self.retries:
                    wait = 1.5 * 2 ** (attempt - 1)
                    eprint(f"  [reintento] {type(e).__name__}: {e} - espera {wait:.1f}s")
                    time.sleep(wait)
                    continue
                raise NetError(f"{type(e).__name__}: {e}") from e
            elapsed = time.perf_counter() - t0
            if status in RETRY_STATUS and attempt <= self.retries:
                wait = _retry_after(hdrs) or 1.5 * 2 ** (attempt - 1)
                eprint(f"  [reintento] HTTP {status} - espera {wait:.1f}s (intento {attempt}/{self.retries})")
                time.sleep(wait)
                continue
            return status, hdrs, parse_body(raw), elapsed


def _retry_after(hdrs) -> float | None:
    value = (hdrs or {}).get("Retry-After") if hdrs else None
    if value and str(value).strip().isdigit():
        return min(float(value), 120.0)
    return None


def parse_body(raw: bytes):
    text = raw.decode("utf-8", errors="replace").strip()
    # Defensa ante la convención "json-comment-filtered" (cuerpo envuelto en /* */).
    if text.startswith("/*") and text.endswith("*/"):
        text = text[2:-2].strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return text[:500]


def auth_problem(version: str, status: int, payload) -> bool:
    if status in (401, 403):
        return True
    if version == "v2" and status == 404 and isinstance(payload, dict):
        return str(payload.get("detail", "")).upper() in AUTH_DETAILS_V2
    return False


def mask(obj):
    if isinstance(obj, dict):
        return {k: (_mask_value(v) if str(k).lower() in PII_KEYS else mask(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [mask(x) for x in obj]
    return obj


def _mask_value(v):
    if v in (None, "") or v == [] or v == {}:
        return v
    if isinstance(v, (dict, list)):
        return mask(v)
    s = str(v)
    return (s[:2] + "***") if len(s) > 4 else "***"


def describe(payload):
    """Devuelve (info, registros) según la forma de la respuesta."""
    if isinstance(payload, list):
        return {"forma": "lista", "registros": len(payload)}, [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict):
        results = payload.get("results")
        if isinstance(results, list):
            info = {
                "forma": "paginada (results/next)",
                "claves": sorted(payload.keys()),
                "count": payload.get("count"),
                "hay_next": bool(payload.get("next")),
                "registros_en_pagina": len(results),
            }
            return info, [r for r in results if isinstance(r, dict)]
        return {"forma": "objeto", "claves": sorted(payload.keys())}, [payload]
    return {"forma": type(payload).__name__}, []


def field_types(records: list, limit: int = 50) -> dict:
    found: dict[str, set] = {}
    for r in records[:limit]:
        for k, v in r.items():
            if v is None:
                t = "null"
            elif isinstance(v, list):
                t = "lista"
            elif isinstance(v, dict):
                t = "objeto"
            else:
                t = type(v).__name__
            found.setdefault(k, set()).add(t)
    return {k: "|".join(sorted(v)) for k, v in sorted(found.items())}


def auto_mode(version: str, path: str) -> str:
    p = path.lower()
    if "documento" in p or "transaccion" in p:
        return "result"
    return "page" if version == "v2" else "none"


def norm_path(path: str) -> str:
    path = path.strip().lstrip("/")
    if not path.endswith("/"):
        path += "/"  # en v2 sin barra final el servidor responde 301
    return path


def report_error(version: str, status: int, payload) -> int:
    if auth_problem(version, status, payload):
        eprint(f"[auth] HTTP {status}: {json.dumps(payload, ensure_ascii=False)[:300]}")
        eprint("       Revisa la API key (variable de entorno) y que la empresa tenga API habilitada.")
        return EXIT_AUTH
    eprint(f"[error] HTTP {status}: {json.dumps(mask(payload), ensure_ascii=False)[:500]}")
    return EXIT_HTTP


# ---------------------------------------------------------------- comandos

def cmd_endpoints(args, client: Client) -> int:
    print(f"{'ver':<4} {'ruta':<32} {'HTTP':<5} {'Allow':<32} vista (v2)")
    for version, path in ENDPOINTS:
        status, hdrs, payload, _ = client.request("OPTIONS", version, path, auth=False)
        allow = (hdrs.get("Allow") if hdrs else "") or ""
        name = payload.get("name", "") if isinstance(payload, dict) else ""
        print(f"{version:<4} {path:<32} {status:<5} {allow:<32} {name}")
        time.sleep(min(args.delay, 0.3))
    return EXIT_OK


def cmd_check(args, client: Client) -> int:
    status, _, payload, elapsed = client.request("GET", "v2", "empresa/parametros/")
    print(f"v2 empresa/parametros/  HTTP {status}  {elapsed:.2f}s")
    if status != 200:
        return report_error("v2", status, payload)
    rows = payload if isinstance(payload, list) else describe(payload)[1]
    for r in rows:
        if isinstance(r, dict):
            valor = r.get("valor") if args.raw else _mask_value(r.get("valor"))
            print(f"   - {r.get('nombre')!s:<40} tipo={r.get('tipo')!s:<10} valor={valor}")
    time.sleep(args.delay)
    status, _, payload, elapsed = client.request(
        "GET", "v1", "registro/documento/", {"result_size": 1, "result_page": 1})
    info, _ = describe(payload)
    print(f"v1 registro/documento/ (1 registro)  HTTP {status}  {elapsed:.2f}s  {info}")
    if status != 200:
        return report_error("v1", status, payload)
    print("[ok] La key es válida para v1 y v2.")
    return EXIT_OK


def cmd_sample(args, client: Client) -> int:
    path = norm_path(args.ruta)
    params = dict(args.param)
    status, _, payload, elapsed = client.request("GET", args.version, path, params)
    print(f"{args.version} {path}  params={params}  HTTP {status}  {elapsed:.2f}s")
    if status != 200:
        return report_error(args.version, status, payload)
    info, records = describe(payload)
    print("forma:", json.dumps(info, ensure_ascii=False))
    print("campos y tipos (primeros registros):")
    for k, t in field_types(records).items():
        print(f"   {k:<32} {t}")
    shown = records[: args.n]
    if not args.raw:
        shown = mask(shown)
    else:
        eprint("[aviso] --raw: la salida puede contener datos personales; no la compartas.")
    print(f"primeros {len(shown)} registro(s):")
    print(json.dumps(shown, ensure_ascii=False, indent=2))
    return EXIT_OK


def cmd_count(args, client: Client) -> int:
    path = norm_path(args.ruta)
    mode = args.paginacion if args.paginacion != "auto" else auto_mode(args.version, path)
    base = dict(args.param)
    print(f"{args.version} {path}  paginación={mode}  filtros={base}")
    total, page, t_all = 0, 1, time.perf_counter()
    while page <= args.max_pages:
        q = dict(base)
        if mode == "result":
            q.update(result_page=page, result_size=args.page_size)
        elif mode == "page":
            q["page"] = page
        status, _, payload, elapsed = client.request("GET", args.version, path, q)
        if status != 200:
            return report_error(args.version, status, payload)
        info, records = describe(payload)
        n = len(records)
        total += n
        extra = f", count={info.get('count')}" if info.get("count") is not None else ""
        print(f"  página {page}: {n} registros, {elapsed:.2f}s{extra}"
              + (", next=sí" if info.get("hay_next") else ""))
        if mode == "none" or n == 0:
            break
        if mode == "result" and n < args.page_size:
            break
        if mode == "page" and not info.get("hay_next"):
            break
        page += 1
        time.sleep(args.delay)
    else:
        eprint(f"[aviso] Se alcanzó --max-pages={args.max_pages}; puede haber más registros.")
    print(f"total registros: {total}  ({time.perf_counter() - t_all:.1f}s)")
    return EXIT_OK


def cmd_pagesize(args, client: Client) -> int:
    path = norm_path(args.ruta)
    mode = args.paginacion if args.paginacion != "auto" else auto_mode(args.version, path)
    base = dict(args.param)
    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]
    print(f"{args.version} {path}  paginación={mode}  filtros={base}")
    for size in sizes:
        q = dict(base)
        if mode == "result":
            q.update(result_page=1, result_size=size)
        else:
            q.update(page=1, page_size=size)
        status, _, payload, elapsed = client.request("GET", args.version, path, q)
        if status != 200:
            return report_error(args.version, status, payload)
        _, records = describe(payload)
        print(f"  tamaño pedido {size:>5}: {len(records):>5} registros, {elapsed:.2f}s")
        time.sleep(args.delay)
    return EXIT_OK


# ---------------------------------------------------------------- CLI

def parse_kv(text: str):
    if "=" not in text:
        raise argparse.ArgumentTypeError("usa el formato clave=valor")
    k, v = text.split("=", 1)
    return k.strip(), v.strip()


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Sondeo de solo lectura de la API de Siigo Contífico.")
    p.add_argument("--key-env", default="CONTIFICO_API_KEY",
                   help="variable de entorno con la API key (default: CONTIFICO_API_KEY)")
    p.add_argument("--delay", type=float, default=1.0, help="pausa entre solicitudes en segundos")
    p.add_argument("--timeout", type=float, default=90.0, help="timeout por solicitud en segundos")
    p.add_argument("--retries", type=int, default=3, help="reintentos ante 429/5xx/red")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("endpoints", help="métodos permitidos por endpoint (OPTIONS, sin key)")
    c = sub.add_parser("check", help="valida la API key")
    c.add_argument("--raw", action="store_true", help="no enmascarar valores")

    def common(sp):
        sp.add_argument("ruta", help="ruta relativa, p. ej. contabilidad/asiento/")
        sp.add_argument("--version", choices=["v1", "v2"], default="v2")
        sp.add_argument("--param", type=parse_kv, action="append", default=[],
                        help="filtro clave=valor (repetible)")

    s = sub.add_parser("sample", help="forma, campos y primeros registros")
    common(s)
    s.add_argument("--n", type=int, default=1, help="registros a mostrar")
    s.add_argument("--raw", action="store_true", help="no enmascarar datos personales")

    k = sub.add_parser("count", help="recorre páginas y cuenta registros")
    common(k)
    k.add_argument("--paginacion", choices=["auto", "result", "page", "none"], default="auto")
    k.add_argument("--page-size", type=int, default=100, help="result_size (modo result)")
    k.add_argument("--max-pages", type=int, default=20)

    z = sub.add_parser("pagesize", help="prueba tamaños de página")
    common(z)
    z.add_argument("--paginacion", choices=["auto", "result", "page"], default="auto")
    z.add_argument("--sizes", default="25,50,100,200")
    return p


def main(argv=None) -> int:
    try:  # UTF-8 también cuando la salida va a una tubería o archivo (en Windows sería cp1252)
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    args = build_parser().parse_args(argv)
    key = None
    if args.cmd != "endpoints":
        key = os.environ.get(args.key_env, "").strip()
        if not key:
            eprint(f"[error] La variable de entorno {args.key_env} no está definida.")
            eprint("        Defínela como variable de entorno de usuario (no pases la key por argumento).")
            return EXIT_AUTH
    client = Client(key, timeout=args.timeout, retries=args.retries)
    handlers = {"endpoints": cmd_endpoints, "check": cmd_check, "sample": cmd_sample,
                "count": cmd_count, "pagesize": cmd_pagesize}
    try:
        return handlers[args.cmd](args, client)
    except NetError as e:
        eprint(f"[red] {e}")
        return EXIT_NET
    except KeyboardInterrupt:
        eprint("[interrumpido]")
        return 130


if __name__ == "__main__":
    sys.exit(main())

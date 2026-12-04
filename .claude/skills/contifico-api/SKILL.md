---
name: contifico-api
description: Referencia y herramienta de solo lectura para la API de Siigo Contífico (api.contifico.com, Ecuador). Úsala siempre que la tarea toque Contífico o Siigo Contífico - consultar o extraer asientos contables, plan de cuentas, centros de costo, documentos de venta/compra, cobros, retenciones, bancos, personas, productos o inventario; probar o validar una API key; diseñar paginación, filtros o cargas incrementales; diagnosticar errores 401/404 de la API. Incluye el script contifico_probe.py (sondeo seguro que nunca imprime la key).
---

# API de Siigo Contífico (solo lectura)

Referencia completa en el proyecto: `docs/api-contifico.md` (matriz de endpoints y gotchas) y `docs/api-v2-esquemas.md` (campos v2). Plan de pruebas: `docs/plan-pruebas-api.md`. Actualiza esos archivos y `docs/aprendizajes.md` cuando confirmes algo nuevo.

## Reglas
1. **Solo `GET`/`OPTIONS`.** Nunca `POST/PUT/PATCH/DELETE`: es la contabilidad real de empresas de terceros.
2. **La API key nunca aparece** en código, comandos, archivos, logs, PBIX compartidos ni respuestas. Se lee de la variable de entorno `CONTIFICO_API_KEY` (o `CONTIFICO_API_KEY_<ALIAS>` por empresa con `--key-env`).
3. Una solicitud a la vez, con pausa (≥ 0,5 s). Ante 429 detenerse; no hacer pruebas de carga.
4. No mostrar datos personales sin enmascarar (el script enmascara por defecto).

## Datos esenciales
- Base: `https://api.contifico.com/sistema/api/v1/` y `/v2/` (no hay v3). En v2 usar **siempre barra final** (sin ella → 301).
- Auth: header `Authorization: <API_KEY>` (sin "Bearer"). **1 key = 1 empresa.**
- Errores de auth: v1 → `401` (`"Falta Credenciales."` / `"Error al validar credenciales…"`); **v2 → `404`** (`"AUTHORIZATION NO ENVIADO"` / `"EMPRESA NO ENCONTRADA"`).
- Fechas `dd/mm/yyyy` (excepto filtros de `persona` v2: `AAAA-MM-DD`). Números como texto con punto (`en-US`). v1 responde `Content-Type: text/json-comment-filtered` → parsear como JSON igual.
- `OPTIONS` funciona sin key: métodos (v1) y esquema de campos (v2).

## Endpoints clave para BI
| Necesidad | Endpoint | Paginación / filtros |
|---|---|---|
| Libro diario | **v2** `contabilidad/asiento/` (v1 solo por ID) | `page` → `{results, next}`; `fecha_inicial`, `fecha_final`, `centro_costo` |
| Plan de cuentas | v1/v2 `contabilidad/cuenta-contable/` | sin saldos ni padre; jerarquía por código |
| Centros de costo | `contabilidad/centro-costo/` | `padre_id` |
| Ventas/compras | v1 `registro/documento/` · v2 `documento/` | **`result_page` + `result_size` obligatorios** (si no, carga masiva y timeout); `tipo_registro` CLI/PRO, `tipo`, `fecha_inicial/final` (emisión); v2 `fecha_modificacion` |
| Cobros / retenciones | embebidos en documentos v2 (`cobros[]`, `retenciones[]`) | evitar N+1 |
| Bancos | `banco/cuenta/`, `banco/movimiento/` | movimientos con `fecha_inicial/final` |
| Personas / productos | v2 `persona/`, `producto/` | `page`, `modificados_desde_fecha` |
| Inventario | v2 `movimiento-inventario/` | `fecha_inicial/final`; detalle con `costo_promedio` |
| Validar empresa de la key | v2 `empresa/parametros/` | lista `{nombre, tipo, valor}` |

No hay endpoint de saldos/balance: los estados financieros se calculan desde asientos.

## Script de sondeo
`scripts/contifico_probe.py` (solo biblioteca estándar). Desde la raíz del proyecto:
```
python -I .claude/skills/contifico-api/scripts/contifico_probe.py endpoints          # sin key
python -I .claude/skills/contifico-api/scripts/contifico_probe.py check              # valida la key
python -I .claude/skills/contifico-api/scripts/contifico_probe.py sample contabilidad/asiento/ --version v2 --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026
python -I .claude/skills/contifico-api/scripts/contifico_probe.py count documento/ --version v2 --param tipo_registro=CLI --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026 --page-size 100
python -I .claude/skills/contifico-api/scripts/contifico_probe.py pagesize documento/ --version v2 --sizes 50,100,200 --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026
```
Opciones globales (antes del comando): `--key-env VAR`, `--delay 1.0`, `--timeout 90`, `--retries 3`. `sample --raw` desactiva el enmascarado (evitar).
Códigos de salida: 0 ok · 2 autenticación/key · 3 error HTTP · 4 red.

## Red de este equipo
`curl` de Windows falla por revocación de certificados: usar `curl --ssl-no-revoke`. Git: `git -c http.sslBackend=openssl`. Python funciona sin ajustes. Nunca desactivar la validación de certificados.

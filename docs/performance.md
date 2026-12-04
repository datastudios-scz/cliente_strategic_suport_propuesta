# Performance y estrategia de actualización

> Última actualización: 2026-11-13 (sesión 2: conexión directa Power BI → API, sin base intermedia). Se calibrará con la API key ([plan-pruebas-api.md](plan-pruebas-api.md)).

## 1. Lo que sabemos
| Hecho | Conf. |
|---|---|
| No hay límites de uso publicados ni cabeceras de rate limit en las respuestas observadas | ✅ (ausencia) ❓ |
| Documentos: paginar con `result_size`/`result_page`; con otros nombres la API devuelve todo y provoca timeouts | 🔎 |
| Plan de cuentas: lento con páginas grandes; un cliente público limita a 100 | 🔎 |
| Asientos v2: paginación por `page` (tamaño del servidor, desconocido) + filtros de fecha | 📄🔎 |
| Clientes públicos usan timeouts de 30–60 s y reintentos exponenciales ante 429/5xx/timeouts | 🔎 |
| Movimientos de inventario v1 sin filtro de fecha; v2 sí filtra | 📄 |
| Stock por bodega y cobros/retenciones por documento cuestan 1 llamada por registro (N+1) | 📄 |
| v2 responde 301 si falta la barra final | ✅ |
| Documentos sin filtro por estado/saldo documentado | 📄 ❓ |

## 2. Reglas de consulta desde Power Query
1. Una solicitud a la vez por empresa; no duplicar consultas que pidan lo mismo (referenciar y usar `List.Buffer`).
2. Si el proveedor fija un ritmo: pausas con `Function.InvokeAfter(() => fnContificoGet(...), #duration(0, 0, 0, 1))`.
3. Ventanas mensuales para asientos, documentos y movimientos.
4. Documentos: `result_size=100` como punto de partida (medir 50/100/200). Plan de cuentas ≤ 100 si pagina.
5. Usar cobros y retenciones embebidos en documentos v2 (evitar N+1).
6. Timeout de `Web.Contents`: 2 min por solicitud.
7. Barra final en todas las rutas.

## 3. Actualización incremental de Power BI (sustituye a la capa ETL)
- Tablas grandes (líneas de asiento, documentos, movimientos): política de **actualización incremental**; `RangeStart`/`RangeEnd` se traducen a `fecha_inicial`/`fecha_final` de la API y además se filtran las filas `fecha >= RangeStart and fecha < RangeEnd` (Power BI lo exige).
- Ejemplo de política: conservar 5 años, actualizar los últimos 3 meses. La primera carga trae todo el histórico una sola vez; luego cada actualización consulta solo los meses recientes.
- Cambios en meses antiguos (reaperturas, anulaciones tardías): **actualización completa programada** (p. ej. mensual) o refresco manual de particiones.
- Catálogos (plan de cuentas, centros de costo, personas, productos, bancos): carga completa en cada actualización.
- **Cartera:** los cobros cambian el `saldo` de documentos antiguos que la actualización incremental no vuelve a leer → tabla aparte, no incremental, con los documentos de los últimos N meses (o solo pendientes si el proveedor ofrece ese filtro) ❓ medir volumen.

## 4. Límites del servicio Power BI
- Pro: 8 actualizaciones programadas/día; 2 h por actualización. PPU/Premium: 48/día; 5 h.
- Una actualización fallida conserva los datos de la última exitosa.
- Confirmar los límites que aplican con la licencia de PortalBI.

## 5. Dimensionamiento
Llamadas por actualización ≈ Σ empresas Σ entidades ⌈registros de la ventana / tamaño de página⌉ (+ N+1 si aplica).

Ejemplo ilustrativo (supuestos, **no medidos**): 20 empresas × 3 años × 12.000 asientos/año con páginas de 50 → 720 llamadas por empresa en la **primera carga** (14.400 en total; ~4 h a 1 s por llamada, conviene hacerla por empresa o en varias tandas). Con actualización incremental de 3 meses: ~60 llamadas por empresa (~1.200 en total, ~20 min) por actualización. El límite de 2 h por actualización en Pro hace **obligatoria** la actualización incremental y quizá separar modelos por grupos de empresas.

Medir con la key: latencia por página, tamaño de página por defecto en v2, máximo aceptado y comportamiento ante muchas solicitudes seguidas (sin forzar: detenerse al primer 429).

---
name: powerbi-contifico
description: Patrones de Power BI para datos de Siigo Contífico - Power Query (M) para llamar a la API con paginación, ventanas de fecha y refresco en el servicio; transformación de asientos, plan de cuentas y documentos; medidas DAX de estados financieros calculados desde asientos (saldo a la fecha, estado de resultados), ventas netas y cartera con tramos de vencimiento. Úsala al construir el POC o el modelo semántico de los tableros contables del proyecto Contífico, o cuando se pregunte cómo conectar Power BI a la API de Contífico.
---

# Power BI sobre Contífico

Antes de empezar: lee `docs/modelo-datos.md` (modelo estrella y reglas de negocio) y `docs/arquitectura.md` (fases). Para detalles de la API usa la skill `contifico-api`. Para diseño y autoría de reportes PBIR usa las skills del plugin `powerbi-authoring` (planning → design → authoring) y `semantic-model-authoring` para el modelo.

## Plantillas
- `templates/contifico_funciones.pq`: funciones M (`fnContificoGet`, `fnFechaContifico`, `fnVentanasMensuales`, `fnContificoPaginarResult`, `fnContificoPaginarPage`) y consultas `PlanCuentas`, `AsientoLineas`, `Documentos`.
- `templates/medidas.dax`: medidas de saldo, resultados, ventas, cartera y DSO.
- Estado: **plantillas no probadas con datos reales**; ajustar tras `docs/plan-pruebas-api.md`.

## Reglas para Power Query contra la API
1. **URL base fija** `https://api.contifico.com` y todo lo variable en `RelativePath` y `Query`; si no, el servicio marca "origen de datos dinámico" y no refresca.
2. Credencial del origen: **Anónima** (la key va en el header) y en el servicio activar **"Omitir prueba de conexión"**.
3. Arquitectura vigente: **conexión directa a la API, sin base intermedia ni Fabric** (`docs/arquitectura.md`). La key va en un parámetro por empresa (`ContificoApiKey_<ALIAS>`) y **queda dentro del modelo**: no enviar PBIX con keys; en el servicio, acceso restringido a quien administra el modelo (`docs/seguridad.md`).
4. Valores de `Query` siempre **texto** (`Number.ToText`, `fnFechaContifico`).
5. Documentos: **siempre** `result_size` + `result_page` (sin ellos la API devuelve todo y agota el tiempo). Asientos v2: `page` hasta que `next` sea nulo.
6. Cargar por **ventanas mensuales** (`fnVentanasMensuales`) y deduplicar por `id`.
7. Convertir: fechas `Date.FromText(_, [Format="dd/MM/yyyy", Culture="en-US"])`; importes `Number.FromText(Text.From(_), "en-US")`.
8. `ManualStatusHandling` + mensaje claro: en v2 un **404 puede ser key inválida** ("EMPRESA NO ENCONTRADA").
9. Si aparece un error de Formula.Firewall al combinar parámetros/consultas: niveles de privacidad (Organizacional) o, solo en POC, ignorar niveles en el archivo.
10. Rutas con **barra final** (v2 responde 301 sin ella).
11. Usar `List.Buffer` sobre los registros descargados para no llamar dos veces a la API.
12. **Actualización incremental** en tablas grandes (asientos, documentos): `RangeStart`/`RangeEnd` → `fecha_inicial`/`fecha_final` de la API + filtro de filas `fecha >= RangeStart and fecha < RangeEnd`.
13. **Cartera** en tabla aparte, no incremental: los cobros cambian el saldo de documentos antiguos que las particiones viejas no vuelven a leer.
14. Pausas solo si el proveedor fija un ritmo: `Function.InvokeAfter(() => fnContificoGet(...), #duration(0, 0, 0, 1))`.

## Reglas de modelado
- Clave compuesta (`empresa_id`, `id`) cuando haya varias empresas; dimensión Empresa + RLS si acceden usuarios de las empresas.
- `valor_firmado` = Debe − Haber. Balance = saldo acumulado a la fecha (necesita histórico completo o apertura); Resultados = movimiento del período.
- Grupo EEFF y naturaleza desde el primer dígito del código de cuenta: **validar por empresa**.
- Ventas netas con signo por tipo de documento (NCT resta) y sin anulados.
- `saldo` de documentos es una **foto** al momento de la extracción: la cartera histórica requiere cobros fechados.

## Validaciones obligatorias del POC
1. Descuadre (Debe − Haber) = 0 por asiento y por día.
2. Balance de comprobación de un mes = reporte de Contífico.
3. Ventas del mes = reporte de ventas de Contífico (mismo filtro de anulados y notas de crédito).
4. Cartera total = reporte de cartera de Contífico a la misma fecha.

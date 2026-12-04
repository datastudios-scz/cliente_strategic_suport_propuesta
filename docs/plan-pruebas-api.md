# Plan de pruebas cuando llegue la API key

> Última actualización: 2026-11-13 · Objetivo: convertir los ❓ de [api-contifico.md](api-contifico.md) en ✅ antes de modelar.
> Herramienta: `.claude/skills/contifico-api/scripts/contifico_probe.py` (solo lectura, una solicitud a la vez, enmascara datos personales).

## Preparación
1. Definir la variable de entorno de usuario `CONTIFICO_API_KEY` con la key (Configuración de Windows → Variables de entorno). Para varias empresas: `CONTIFICO_API_KEY_<ALIAS>` y usar `--key-env`.
2. Abrir una terminal nueva en la carpeta del proyecto.
3. Abreviatura usada abajo: `probe` = `python -I .claude/skills/contifico-api/scripts/contifico_probe.py`.
4. Preferir el **sandbox** del proveedor; si es una empresa real, ejecutar fuera de horario laboral.

## Pruebas
| ID | Qué validar | Comando sugerido | Resultado esperado / a registrar |
|---|---|---|---|
| T01 | Métodos por endpoint (sin key) | `probe endpoints` | Igual a la matriz de api-contifico.md §4 |
| T02 | Key válida y empresa correcta | `probe check` | 200 en v1 y v2; ¿`empresa/parametros/` trae RUC/razón social? |
| T03 | Plan de cuentas | `probe sample contabilidad/cuenta-contable/ --version v1` y `--version v2` | Nº de cuentas, formato del código, ¿v2 pagina? |
| T04 | Centros de costo | `probe sample contabilidad/centro-costo/ --version v2` | Jerarquía con `padre_id` |
| T05 | Asientos v2: forma de respuesta | `probe sample contabilidad/asiento/ --version v2 --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026` | ¿`count`/`next`/`results`? Tamaño de página por defecto, orden |
| T06 | Asientos v2: volumen de un mes | `probe count contabilidad/asiento/ --version v2 --param fecha_inicial=01/10/2026 --param fecha_final=31/10/2026 --max-pages 50` | Nº asientos vs libro diario de Contífico |
| T07 | Asientos v2: ¿acepta `page_size`? | `probe pagesize contabilidad/asiento/ --version v2 --paginacion page --sizes 10,50,100,500 --param fecha_inicial=…` | ¿Cambia la cantidad por página? |
| T08 | Asientos: orígenes incluidos | Revisar glosas de `sample --n 20` | ¿Ventas, compras, bancos, nómina, manuales? |
| T09 | Cuadre | Σ Debe = Σ Haber por asiento (en Power Query o script) | 100% cuadrados |
| T10 | Documentos v1 vs v2 | `probe sample registro/documento/ --version v1 --param tipo_registro=CLI --param fecha_inicial=… --param fecha_final=… --param result_size=5 --param result_page=1` y lo mismo con `documento/ --version v2` | Diferencias de campos; contenido de `subtotal_12` con IVA 15% |
| T11 | Filtro `fecha_modificacion` (v2) | `probe sample documento/ --version v2 --param fecha_modificacion=<ayer> --param result_size=50 --param result_page=1` | ¿Modificados ese día o desde ese día? |
| T12 | Tamaño de página de documentos | `probe pagesize documento/ --version v2 --sizes 50,100,200,500 --param fecha_inicial=… --param fecha_final=…` | Latencia y máximo aceptado |
| T13 | Cobros y retenciones en el listado | `sample` de T10/T11 | ¿Vienen embebidos sin llamar por documento? |
| T14 | Personas v2 | `probe count persona/ --version v2 --max-pages 5` y `--param modificados_desde_fecha=…` | Forma de paginación; formato de fecha del filtro |
| T15 | Productos v2 | `probe sample producto/ --version v2` | `cantidad_stock`, cuentas contables |
| T16 | Bancos | `probe sample banco/cuenta/ --version v2` y `probe sample banco/movimiento/ --version v1 --param fecha_inicial=… --param fecha_final=…` | ¿El filtro es por emisión o por modificación? |
| T17 | Inventario v2 | `probe sample movimiento-inventario/ --version v2 --param fecha_inicial=… --param fecha_final=…` | `costo_promedio` poblado |
| T18 | `registro/transaccion/` (v1) | `probe sample registro/transaccion/ --version v1 --param result_size=5 --param result_page=1` | ¿Qué es? ¿Sirve para flujo de caja? |
| T19 | Ritmo y límites | `probe count …` con `--delay 0.5` sobre ~20 páginas | Latencias; **detenerse al primer 429** (no forzar) |
| T20 | Conciliación funcional | Balance de comprobación de un mes calculado vs reporte de Contífico | Diferencia cero (o explicada) |

## Registro de resultados
| ID | Fecha | Resultado | Acción (actualizar doc / decisión) |
|---|---|---|---|
| | | | |

Al terminar: pasar los hallazgos a [aprendizajes.md](aprendizajes.md), actualizar los ❓ en [api-contifico.md](api-contifico.md) y las decisiones D-004/D-005 en [decisiones.md](decisiones.md).

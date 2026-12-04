# API de Contífico — referencia técnica

> Última actualización: 2026-11-13 · Fuentes: documentación pública v1, pruebas sin credenciales contra el servidor real, especificación OpenAPI v2 (copia de terceros) y código público de integraciones en producción.
> Esquemas de campos de la v2: [api-v2-esquemas.md](api-v2-esquemas.md).

**Leyenda de confianza**
- ✅ **Verificado**: probado contra `api.contifico.com` el 2026-11-13 (sin credenciales: métodos HTTP, errores, cabeceras, esquemas vía `OPTIONS`) o leído en fuente oficial.
- 📄 **Documentado**: está en la documentación (v1 oficial u OpenAPI v2), sin probar con datos reales.
- 🔎 **Evidencia de terceros**: deducido de código público que consume la API en producción.
- ❓ **Por verificar**: hipótesis a confirmar con API key o con el proveedor.

## 1. Resumen ejecutivo
- API REST/JSON sobre HTTPS, autenticada con **una API key por empresa** en el header `Authorization` (valor crudo, **sin** "Bearer"). ✅
- Hay **dos versiones vivas**: **v1** (documentación pública en contifico.github.io, sin actualizar desde 2022) y **v2** (Django REST Framework; su documentación "Documentacion API V2" no está publicada en el sitio oficial, conseguimos una copia vía un repositorio público 🔎). ✅
- **Lo más importante para BI:** el **libro diario (asientos) solo se lista con la v2**: `GET /api/v2/contabilidad/asiento/` con `page`, `fecha_inicial`, `fecha_final` y `centro_costo`. En v1 solo se consulta un asiento por ID. 📄✅
- **No existe endpoint de saldos, balance de comprobación ni estados financieros**: se calculan desde los asientos (para el Balance General hace falta todo el histórico o saldos de apertura). 📄
- La API está pensada para **integraciones transaccionales** (e-commerce/POS: crear facturas, clientes, productos), no para analítica: paginación inconsistente, sin límites publicados y sin filtro "modificado desde" en todos los recursos.
- **Costo:** no hay evidencia de cobro por llamada; el acceso depende del **plan** de cada empresa → [costos-licenciamiento.md](costos-licenciamiento.md).

## 2. Datos generales
| Tema | Detalle | Conf. |
|---|---|---|
| Base URL v1 | `https://api.contifico.com/sistema/api/v1/` | ✅ |
| Base URL v2 | `https://api.contifico.com/sistema/api/v2/` | ✅ |
| v3 | No existe (404) | ✅ |
| Barra final | En v2 las rutas **requieren `/` al final**; sin ella el servidor responde **301** (algunos clientes HTTP descartan `Authorization` al seguir la redirección → usar siempre la barra) | ✅ |
| Autenticación | `Authorization: <API_KEY>`. La key la emite soporte de Contífico para **una** empresa | ✅📄 |
| Token POS | `pos` (UUID de 36 caracteres): solo para **escritura** (crear documentos, personas…). **No lo necesitamos** | 📄 |
| Formato | JSON. v1 responde `Content-Type: text/json-comment-filtered` (atípico): parsear el cuerpo como JSON igual. v2 responde `application/json` | ✅ |
| Fechas | Texto `dd/mm/yyyy` en respuestas y casi todos los filtros. **Excepción:** `fecha_inicial/fecha_final` de `persona` v2 usan `AAAA-MM-DD` | 📄 |
| Números | Decimales como texto con punto (`"11200.0"`) → convertir con cultura `en-US` | 📄 |
| IDs | "id de integración" alfanumérico de 16 caracteres (p. ej. `GOjZdyPoooTybJ4m`) | 📄 |
| Transporte | HTTPS con HSTS (`max-age=31536000; includeSubDomains; preload`) | ✅ |
| CORS | `Access-Control-Allow-Origin: *` → **nunca** poner la key en JavaScript de un frontend | ✅ |
| Rate limit | **No documentado.** Sin cabeceras `X-RateLimit-*` ni `Retry-After` en las respuestas observadas (401/404) | ✅❓ |
| Tecnología | Django; la v2 es Django REST Framework (`OPTIONS` devuelve nombre de vista y esquema de campos **sin autenticación**) | ✅ |

## 3. Autenticación y errores (verificado 2026-11-13)
| Caso | v1 | v2 |
|---|---|---|
| Sin `Authorization` | `401` `{"mensaje": "Falta Credenciales."}` | `404` `{"detail":"AUTHORIZATION NO ENVIADO"}` |
| Key inválida | `401` `{"mensaje": "Error al validar credenciales Empresa matching query does not exist."}` | `404` `{"detail":"EMPRESA NO ENCONTRADA"}` |
| `OPTIONS` sin key | `200`, header `Allow` | `200`, JSON con vista y esquema |

Implicaciones:
- **1 API key = 1 empresa** (el error v1 busca la "Empresa" a partir de la key).
- En **v2 un 404 puede ser un problema de autenticación**: revisar `detail` antes de concluir "no existe".
- Códigos documentados en v1: 200, 201, 400, 401, 403, 404, 500.

## 4. Matriz de endpoints útiles para BI
Métodos según `OPTIONS` del 2026-11-13. "Pag." = paginación.

| Dominio | Endpoint (lectura) | v1 | v2 | Pag. | Filtros clave | Uso en BI | Prioridad |
|---|---|---|---|---|---|---|---|
| Contabilidad | `contabilidad/asiento/` | GET por ID (📄); la colección anuncia `GET, POST` ❓ | **GET listado** 📄 | v2: `page` → `{results, next}` 🔎 | `fecha_inicial`, `fecha_final` (dd/mm/aaaa), `centro_costo` | Libro diario/mayor, EEFF | **Crítica** |
| Contabilidad | `contabilidad/cuenta-contable/` | GET | GET | No documentada | `tipo` (G/C) | Plan de cuentas | Crítica |
| Contabilidad | `contabilidad/centro-costo/` | GET | GET | No documentada | `tipo` | Centros de costo | Alta |
| Ventas/compras | `registro/documento/` (v1) · `documento/` (v2) | GET | GET | `result_page` + `result_size` (v1 y v2) | `tipo_registro` (CLI/PRO), `tipo`, `fecha_inicial/final` (emisión), `fecha_emision`, `fecha_vencimiento`, `fecha_creacion`, `persona_id`, `persona_identificacion`, `bodega_id`; **v2: `fecha_modificacion`** | Ventas, compras, CxC/CxP, impuestos | **Crítica** |
| Ventas/compras | `documento/{id}/cobro/` | GET | GET | — | — | Cobros (si no vienen embebidos) | Media |
| Ventas/compras | `documento/{id}/retencion/` | GET | (embebidas en v2) | — | — | Retenciones | Media |
| Ventas/compras | `documento/{id}/forma_pago/` | — | GET | — | — | Plazos/forma de pago | Baja |
| Ventas/compras | `documento/{id}/estado/` (v1) · `documento/estado/{id}/` (v2) | GET | GET | — | — | Estado SRI | Baja |
| Ventas/compras | `registro/transaccion/` | GET | 404 | `result_*` 🔎 | ❓ | ❓ (¿cobros/pagos?) | Investigar |
| Bancos | `banco/cuenta/` | GET | GET | No | — | Cuentas bancarias | Alta |
| Bancos | `banco/movimiento/` | GET | GET | No documentada | `fecha_emision`, `fecha_inicial/final` (¿emisión o modificación? ❓) | Flujo de caja | Alta |
| Personas | `persona/` | GET | GET | v2: `page` 📄 | v1: `identificacion`, `fecha_inicial/final` (último cambio), `filtro`, `categoria_id`; v2: `page`, `modificados_desde_fecha`, `es_cliente`, `es_proveedor` (1/0), `estado`, `search`, `tipo` | Clientes/proveedores | Alta |
| Inventario | `producto/` | GET | GET | v2: `page` 📄 | `fecha_inicial/final` y `modificados_desde_fecha` (último cambio), `filtro`, `categoria_id`, `estado`, `codigo`, `codigo_barra` | Productos, stock total | Media |
| Inventario | `producto/{id}/stock/` | GET | GET | — | — | Stock por bodega (1 llamada por producto) | Baja |
| Inventario | `categoria/`, `bodega/`, `marca/`, `variante/` | GET | GET | No | fecha de último cambio (algunos) | Dimensiones | Media |
| Inventario | `unidad/` | — | GET | — | — | Unidades | Baja |
| Inventario | `movimiento-inventario/` | GET (sin filtro de fecha) | GET | ❓ | v1: `estado`, `tipo`; **v2: `fecha_inicial/final`, `bodega_id`** | Kardex, **costo promedio** (v2) | Media |
| Inventario | `inventario/guia/` | GET | GET | — | — | Guías de remisión | Baja |
| RRHH | `rrhh/rol-pago/` | GET | 404 | — | **obligatorios:** `cedula`, `periodo` (P/S/M), `anio`, `mes` | Nómina (1 llamada por empleado y período) | Baja (sensible) |
| Empresa | `empresa/parametros/` | — | GET | — | — | Validar a qué empresa pertenece cada key ❓ | Alta (control) |
| POS | `caja/` | GET | 404 | — | — | Cajas POS | Baja |

No relevantes: boletería, turismo (islas/reservas), domicilio (Glovo/Uber).

## 5. Detalle por dominio
### 5.1 Contabilidad
**Plan de cuentas** (`cuenta-contable`): `id`, `codigo` (p. ej. `1.1.01`), `nombre`, `tipo` (`G` grupo / `C` cuenta de movimiento). 📄
- **Sin saldos ni `padre_id`**: la jerarquía se deriva del **código** ❓ (confirmar formato real).
- En producción responde lento con páginas grandes; un cliente público limita a 100 registros por llamada. 🔎

**Centros de costo**: `id`, `codigo`, `nombre`, `tipo` (`T` transaccional / `G` grupo), `padre_id`, `estado` (A/I). 📄

**Asientos (libro diario)**
- v1: solo `GET /contabilidad/asiento/{id}/` y `POST` para crear. 📄
- **v2: `GET /api/v2/contabilidad/asiento/`** con `page`, `fecha_inicial`, `fecha_final` (DD/MM/AAAA) y `centro_costo` (id). 📄 Respuesta paginada estilo DRF (`results` + `next`); un ETL público recorre `next` hasta que es nulo. 🔎
- Campos: `id`, `fecha` (dd/mm/yyyy), `glosa`, `detalles[]` con `cuenta_id`, `centro_costo_id`, `tipo` (`D` debe / `H` haber), `valor`. ✅ (esquema vía OPTIONS)
- **No trae** número de asiento, origen (venta/compra/banco/nómina), documento relacionado, estado ni fecha de modificación. ❓ preguntar al proveedor.
- Estados financieros: Balance = saldo acumulado por cuenta hasta la fecha (requiere histórico completo o apertura); Resultados = movimiento del período en cuentas de ingresos/costos/gastos.

### 5.2 Documentos (ventas y compras)
- v1 listado: `GET /api/v1/registro/documento/` (el índice de la doc v1 menciona `/documento/`; ambas rutas existen según OPTIONS ✅).
- v2 listado: `GET /api/v2/documento/` (en v2 `registro/documento/` da 404 ✅).
- **Paginación:** `result_size` + `result_page`. 🔎 Advertencia de producción: con otros nombres de parámetro la API **ignora la paginación** y devuelve cargas masivas que agotan el tiempo de espera.
- `tipo_registro`: `CLI` (ventas) / `PRO` (compras).
- `tipo_documento`: `FAC` factura, `NCT` nota de crédito, `LQC` liquidación de compra, `PRE` prefactura, `COT` cotización, `OCV` orden de compra-venta, `NVE` nota de venta, `DNA` documento no autorizado. 📄
- `estado`: `P` pendiente, `C` cobrado, `G` pagado, `A` anulado, `E` generado, `F` facturado; además `anulado` (bool). 📄
- Importes: `subtotal_0`, `subtotal_12`, `iva`, `ice`, `servicio`, `total`, `saldo` (pendiente), `saldo_anticipo`. **Desde el 1-abr-2024 la tarifa general de IVA en Ecuador es 15%, pero el campo sigue llamándose `subtotal_12`** en el esquema v2 actual ✅ → tratarlo como "subtotal gravado" ❓.
- Fechas: `fecha_emision`, `fecha_vencimiento`, `fecha_creacion`; **v2 añade `fecha_modificacion`** (campo ✅, filtro 📄) → base de las cargas incrementales.
- Detalle (`detalles[]`): `producto_id`, `cantidad`, `precio`, `porcentaje_descuento`, `porcentaje_iva`, `base_cero`, `base_gravable`, `base_no_gravable`, ICE/IRBPNR; v2 añade `cuenta_id`, `centro_costo_id`, `producto_nombre`, `codigo_imp_iva`, `codigo_imp_ret`.
- Cobros embebidos (`cobros[]`; v2 también `cobros_read_only[]`): `forma_cobro` (`EF` efectivo, `CQ` cheque, `TC` tarjeta, `TRA` transferencia), `monto`, `fecha`, `cuenta_bancaria_id`…
- Retenciones embebidas en v2 (`retenciones[]`): `codigo_sri`, `tipo`, `base`, `porcentaje`, `valor`, `fecha_emision`, `fecha_periodo_fiscal`… → tableros tributarios.
- SRI: `electronico`, `autorizacion`, `firmado`; v2: `autorizado_sri`, `enviado_sri`; enlaces `url_ride` (PDF) y `url_xml`.
- Cruces (aplicar NC/anticipos a facturas): solo `POST`, **no se pueden leer** → el `saldo` del documento es la fuente de verdad del pendiente.

### 5.3 Bancos
- Cuentas: `id`, `nombre`, `numero`, `tipo_cuenta` (CC/CA), `saldo_inicial`, `fecha_corte`, `estado`; v2 añade `cuenta_contable` y `nombre_banco`. **No trae saldo actual.**
- Movimientos: `id`, `fecha_emision`, `numero_comprobante`, `tipo` (`D` depósito, `N` transferencia ingreso, `X` tarjeta ingreso, `C` cheque egreso, `T` transferencia egreso), `tipo_registro` (I/E), `persona`, `cuenta_bancaria_id`, `detalles[]` (`monto`, `cuenta_id`, `centro_costo_id`).
- La doc v1 describe `fecha_inicial/final` de movimientos como "fecha de última modificación" (texto copiado de otra página) ❓.

### 5.4 Personas (clientes, proveedores, empleados)
- Roles: `es_cliente`, `es_proveedor`, `es_empleado`, `es_vendedor`, `es_corporativo`.
- Identificación: `cedula`, `ruc`, `tipo` (N natural, J jurídica, I sin id, P placa), `es_extranjero`.
- Contacto (datos personales): `razon_social`, `nombre_comercial`, `email`, `telefonos`, `direccion`.
- v2 añade `dias_credito`, `cupo_credito`, `vendedor_asignado`, `cuenta_por_cobrar_id`, `cuenta_por_pagar_id`, `fecha_modificacion` y **`sueldo`** (sensible → excluir).

### 5.5 Inventario
- Producto: `codigo`, `nombre`, `tipo` (PRO/SER), `tipo_producto` (SIM/COM/COP/PRO), `categoria_id`, `marca_id`, `pvp1..pvp4`, `cantidad_stock` (total), `minimo`, `cuenta_venta_id`, `cuenta_compra_id`, `cuenta_costo_id`, `costo_maximo`. **Sin costo promedio en el producto.**
- Movimientos v2: detalle con `precio`, `cantidad` y **`costo_promedio`** → costo de ventas y margen ❓ validar.
- Stock por bodega: `GET producto/{id}/stock/` (una llamada por producto).

### 5.6 Nómina (RRHH)
`GET /api/v1/rrhh/rol-pago/?cedula=&periodo=&anio=&mes=` — todos obligatorios → una llamada por empleado y período. Sueldos = datos **sensibles**. Fuera del MVP.

## 6. Paginación (resumen)
| Recurso | Esquema | Fin de datos |
|---|---|---|
| Documentos v1/v2 | `result_page`, `result_size` → lista JSON | página vacía o con menos de `result_size` |
| Asientos v2 | `page` → `{results, next}` 🔎 | `next` nulo |
| Personas, productos v2 | `page` 📄 (forma de respuesta ❓) | `next` nulo / página vacía |
| Catálogos v1 (cuentas, centros, bancos, bodegas…) | sin paginación documentada (lista completa) | — |
| Tamaño máximo de página | **Desconocido** ❓ | — |

## 7. Peculiaridades ("gotchas")
1. Documentación pública v1 desactualizada (contenido editado por última vez en jun-2022): IVA 12%, rutas inconsistentes, textos copiados entre páginas.
2. `Content-Type` atípico en v1. Por defensa, si el cuerpo empezara con `/*` (convención "comment-filtered"), quitar el comentario antes de parsear.
3. Errores de autenticación distintos: v1 → 401, v2 → 404.
4. Formatos de fecha mezclados (dd/mm/aaaa vs AAAA-MM-DD en `persona` v2).
5. Números como texto.
6. Sin filtro de "modificado desde" para asientos ❓ → re-extraer ventanas recientes.
7. Sin endpoint de eliminaciones: lo borrado deja de aparecer → reconciliar por ventanas.
8. Cobros y cruces vía API solo para documentos creados por API (afecta a escritura, no a lectura).
9. Campos de módulos adicionales (Comisariato, SuperEasy, Glovo/Uber) aparecen o no según la empresa.
10. v2 exige barra final en las rutas (301 sin ella).

## 8. Fuentes
- Documentación pública v1: https://contifico.github.io/ (repo `contifico/contifico.github.io`; último commit 2023-06-21).
- OpenAPI "Documentacion API V2" (copia en repo MIT `mcphub-ec/mcp-contifico`, archivo `docs/openapiv2.yaml`): https://github.com/mcphub-ec/mcp-contifico
- ETL Contífico → PostgreSQL → Power BI que usa v2 para asientos: https://github.com/ElianaEras/contifico_etl
- Cliente con notas de producción (paginación y timeouts): https://github.com/IlPicasso/InventarioContifico
- Pruebas propias del 2026-11-13 (OPTIONS, 401/404, cabeceras): ver [aprendizajes.md](aprendizajes.md).

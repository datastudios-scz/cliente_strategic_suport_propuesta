# API v2 — esquemas de campos y parámetros

> Última actualización: 2026-11-13.
> **Cómo se obtuvo:** `OPTIONS` sin credenciales sobre cada endpoint v2 (Django REST Framework devuelve el nombre de la vista y el esquema del serializador en `actions.POST`) + parámetros de consulta de la especificación OpenAPI "Documentacion API V2" (copia en `mcphub-ec/mcp-contifico`).
> **Limitación:** el esquema describe el serializador; se espera que el `GET` devuelva los mismos campos (incluidos los de solo lectura), pero ❓ confirmar con datos reales.
> Notación: `*` obligatorio para crear · `ro` solo lectura · `(n)` longitud máxima.

## Contabilidad
### `contabilidad/asiento/` — vista "Asiento Viewset List" (`GET, POST, HEAD, OPTIONS`)
| Campo | Tipo | Notas |
|---|---|---|
| id* | string | id de integración |
| fecha* | date | dd/mm/yyyy |
| glosa* | string | descripción |
| detalles[] | ro | `cuenta_id`, `centro_costo_id`, `tipo` (D/H), `valor` |

Parámetros GET: `page`, `fecha_inicial`, `fecha_final` (DD/MM/AAAA), `centro_costo` (id). Detalle: `GET contabilidad/asiento/{id}/`.

### `contabilidad/cuenta-contable/` — "Cuenta Contable Viewset List"
`id*`, `nombre*` (300), `codigo*` (30), `tipo` (G/C).

### `contabilidad/centro-costo/` — "Centro Costo Viewset List"
`id*`, `nombre*` (300), `codigo*` (50), `tipo` (G/T), `padre_id` (ro), `estado` (A/I).

## Documentos — `documento/` — "Documento Viewset List" (`GET, POST, HEAD, OPTIONS`)
Parámetros GET: `tipo_registro` (CLI/PRO), `tipo` (FAC, LQC, PRE, NCT, COT, OCV, NVE, DNA), `fecha_emision`, `fecha_vencimiento`, `fecha_creacion`, **`fecha_modificacion`**, `fecha_inicial`/`fecha_final` (sobre emisión), `persona_identificacion`, `persona_id`, `bodega_id`, `result_size`, `result_page`.

**Cabecera**
| Grupo | Campos |
|---|---|
| Identidad | `id` (ro), `documento` (17, número), `tipo_registro`* (3), `tipo_documento`* (3), `autorizacion` (49), `electronico`, `estado` (1), `anulado`, `entregado`, `firmado` |
| Fechas | `fecha_emision`*, `hora_emision`, `fecha_vencimiento`, `fecha_creacion` (ro), **`fecha_modificacion` (ro)** |
| Importes | `subtotal_0`*, `subtotal_12`*, `subtotal` (ro), `iva`*, `ice`, `servicio`, `total`*, `saldo` (ro), `saldo_anticipo` (ro), `numero_cuotas` (ro) |
| Personas | `persona_id` (ro), `persona`, `cliente`, `vendedor`, `vendedor_id`, `vendedor_identificacion` |
| Relaciones | `documento_relacionado_id`, `reserva_relacionada`, `caja_id`, `pos` (ro) |
| SRI | `autorizado_sri`, `enviado_sri`, `correo_enviado`, `retencion_autorizado_sri`, `retencion_firmado`, `retencion_enviado_sri`, `retencion_correo_enviado`, `url_ride` (ro), `url_xml` (ro) |
| Otros | `descripcion`*, `referencia`* (300), `adicional1`, `adicional2`, `placa`, `tipo_descuento`, `logistica`, `tipo_domicilio`, `orden_domicilio_id`, `tarjeta_consumo_id`, `fecha_evento`, `hora_evento`, `direccion_evento`, `pax` |

**`detalles[]`**: `producto_id`, `producto_nombre` (ro), `cantidad`*, `precio`*, `porcentaje_descuento`*, `porcentaje_iva`*, `base_cero`*, `base_gravable`*, `base_no_gravable`*, `porcentaje_ice`, `valor_ice`, `ibpnr`, `cuenta_id`, `centro_costo_id` (ro), `codigo_imp_iva`, `codigo_imp_ret`, `serie` (300), `descripcion` (300), `nombre_manual`, `peso`, `volumen`, `color_id`, `descuento_unitario{}`, `detalle_producto{}` (muchos campos de módulos adicionales).

**`cobros[]`** (y `cobros_read_only[]`, que además trae `fecha_creacion`): `id` (ro), `fecha`, `forma_cobro`* (EF/CQ/TC/TRA), `monto`*, `cuenta_bancaria_id`, `numero_comprobante` (15), `numero_cheque` (15), `fecha_cheque`, `caja_id`, `tipo_ping`, `lote` (30), `monto_propina`, `bin_tarjeta`, `numero_tarjeta` (ro), `nombre_tarjeta` (ro), `tipo_banco` (ro).

**`retenciones[]`**: `fecha_emision`*, `fecha_registro`, `fecha_periodo_fiscal`*, `numero_comprobante`* (17), `tipo`* (2), `codigo_sri`* (5), `base`*, `porcentaje`*, `valor`*, `autorizacion` (49), `electronico`, `gasto`, `retencion`, `documento` (ro), `liquidacion` (ro), `num_recap` (ro), `tipo_documento_reembolso` (ro), `importado` (ro), `excluir_secuencia` (ro).

Subrecursos: `documento/{id}/cobro/`, `documento/{id}/forma_pago/` (`forma_pago`, `plazo`, `unidad`, `valor`), `documento/estado/{id}/` (Firmado / Enviado SRI / Autorizado / No Firmado).

## Bancos
- `banco/cuenta/` — "Cuenta Banco List": `id`, `nombre`*, `numero`*, `tipo_cuenta`*, `cuenta_contable`*, `saldo_inicial`*, `fecha_corte`* (date), `estado`*, `nombre_banco`*.
- `banco/movimiento/` — "Movimiento Banco List" (`GET, HEAD, OPTIONS`): esquema no expuesto (solo lectura). Campos según v1: ver [api-contifico.md](api-contifico.md) §5.3.

## Personas — `persona/` — "Persona View Optimizada List"
Parámetros GET: `page`, `search` (razón social, nombre comercial, cédula, RUC), `modificados_desde_fecha`, `fecha_inicial`/`fecha_final` (**AAAA-MM-DD**), `es_cliente`/`es_proveedor` (1/0), `estado` (A/I), `tipo` (N/J/I/P), `categoria_id`.

| Grupo | Campos |
|---|---|
| Identidad | `id`, `tipo`* (N/J/I/P), `cedula` (20), `ruc` (13), `placa` (13), `es_extranjero`, `personaasociada_id` |
| Roles | `es_cliente`, `es_proveedor`, `es_empleado`, `es_vendedor`, `es_corporativo` |
| Contacto (PII) | `razon_social`*, `nombre_comercial` (300), `email`*, `telefonos`, `direccion` |
| Comercial | `dias_credito`, `cupo_credito`, `aplicar_cupo` (ro), `porcentaje_descuento` (ro), `pvp_default`, `vendedor_asignado{id, nombre}` (ro), `categoria_id` (ro), `categoria_nombre` (ro) |
| Contable | `cuenta_por_cobrar_id{id, id_integracion}`, `cuenta_por_pagar_id{id, id_integracion}`, `banco_codigo_id` (ro), `tipo_cuenta` (ro) |
| Sensibles | **`sueldo`**, `numero_tarjeta` (ro) → no extraer |
| Control | `fecha_modificacion` (datetime), `adicional1..4_cliente` (ro), `adicional1..4_proveedor` (ro) |

## Inventario
- `producto/` — "Producto View Optimizada List". Parámetros: `page`, `modificados_desde_fecha`, `fecha_inicial`/`fecha_final` (último cambio), `filtro`, `categoria_id`, `estado`. Campos: `id` (ro), `codigo`* (25), `codigo_auxiliar` (25), `nombre`*, `descripcion`, `tipo` (PRO/SER), `tipo_producto` (SIM/COM/PRO/COP), `estado` (A/I), `unidad`, `categoria_id`, `marca_id` (ro), `marca_nombre` (ro), `pvp1..pvp4`, `pvp_manual`*, `porcentaje_iva`, `porcentaje_ice`, `valor_ice`, `minimo`, `cantidad_stock` (ro), `costo_maximo` (ro), `cuenta_venta_id`/`cuenta_compra_id`/`cuenta_costo_id` (ro), `codigo_barra` (50), `codigo_proveedor` (200), `fecha_creacion` (ro), `lead_time` (ro), `producto_base_id`, `nombre_producto_base`, `detalle_variantes`, `personalizado1/2`, campos de módulos adicionales (ro).
- `producto/{id}/stock/`: `bodega_id`, `bodega_nombre`, `cantidad`.
- `movimiento-inventario/` — "Movimiento Inventario List". Parámetros: `fecha_inicial`/`fecha_final`, `bodega_id`, `estado` (G/P), `tipo` (ING/EGR/TRA/AJU). Campos: `id`, `codigo` (ro), `tipo` (ro), `fecha`*, `bodega_id` (ro), `bodega_destino_id` (ro), `estado` (P/G), `descripcion`*, `total`, `generar_asiento` (ro), `cuenta_id` (ro), `proyecto` (ro), `codigo_interno` (16), `detalles[]`: `id`, `producto_id` (ro), `cantidad`, `precio`, **`costo_promedio`**, `unidad` (ro), `serie` (ro), `edicion` (ro).
- `categoria/` — "Categoria Producto View Set2 List": `id`, `nombre`*, `cuenta_venta`. Parámetros: `modificados_desde_fecha`, `search_exact`, `tipo`.
- `bodega/` — "Bodega List": `id`, `codigo`* (100), `nombre`* (300), `venta`*, `compra`*, `produccion`*. Parámetros: `fecha_inicial`/`fecha_final` (último cambio).
- `marca/` — "Marca Viewset List": `id`, `nombre`* (50).
- `variante/` — "Variante Viewset List" (solo lectura; esquema no expuesto).
- `unidad/` — "Unidad List": `id`, `nombre`.
- `inventario/guia/` — "Guia Remision Viewset List" (solo lectura; esquema no expuesto).

## Empresa
- `empresa/parametros/` — "Parametros List": lista de `{nombre, tipo, valor}`. ❓ Verificar si incluye RUC y razón social (útil para validar que cada key corresponde a la empresa esperada).

## No existen en v2 (404 al 2026-11-13)
`registro/documento/`, `registro/transaccion/`, `rrhh/rol-pago/`, `caja/` → usar v1.

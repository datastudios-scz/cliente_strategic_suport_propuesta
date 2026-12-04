# Qué pedir: a la firma y al proveedor (Siigo Contífico)

> **Entregable para enviar:** [`entregables/Solicitud_API_Contifico.docx`](../entregables/Solicitud_API_Contifico.docx) — carta formal de la firma a Siigo Contífico (primera persona, sin temas internos), con campos a completar resaltados en amarillo y anexo técnico. Este archivo .md es la versión interna con el porqué de cada punto.
> **Regla:** lo que va al proveedor no menciona nada nuestro (empresa piloto, arquitectura, Power BI/PortalBI, datastudio.es, cotización). Solo lo que la firma pediría directamente.

> Última actualización: 2026-11-13 (sesión 2: ajustado a **conexión directa Power BI → API**, sin base intermedia).
> **A** datos que la firma nos pasa antes · **B** lo que la firma pide al proveedor (con el porqué) · **C** correo listo · **D** anexo técnico para el equipo del proveedor · **E** lo que ya sabemos (no preguntar) · **F** registro de respuestas.

## A. Lo que necesitamos de la firma antes de escribir al proveedor
1. Lista de empresas (RUC y razón social) que entran al proyecto y cuál será la **piloto**.
2. Plan de Contífico de la firma y de cada empresa (Plan Contador, Facturación Electrónica, Sistema Contable Esencial/Plus/Premium…).
3. Módulos que usa cada empresa (contabilidad, bancos, inventario, nómina, centros de costo).
4. Desde qué año hay información en Contífico y si existe asiento de apertura.
5. Quién será el contacto con el proveedor y quién recibirá y custodiará las API keys.

## B. Lo que la firma debe pedir/preguntar al proveedor
### B1. Habilitación y costo (define la cotización)
| # | Pedido / pregunta | Por qué |
|---|---|---|
| 1 | ¿Qué se necesita para habilitar la API en **cada empresa** que la firma administra? ¿Se puede activar como **complemento** en empresas del **Plan Contador** sin cambiar su plan? ¿Costo por empresa? ¿Precio por volumen o credencial **multiempresa** para contadores? | En la web la API solo figura en Sistema Contable Plus/Premium y Gestión Plus (esta sin contabilidad); **no** en Plan Contador, Esencial ni Facturación Electrónica |
| 2 | ¿Hay **costo por llamada**, cuota o límite mensual? ¿Qué significa "API Key (1)" frente a "(Ilimitado)"? | No encontramos cobro por llamada; conviene tenerlo por escrito |

### B2. Credenciales
| # | Pedido / pregunta | Por qué |
|---|---|---|
| 3 | Una **API key por empresa**, de **solo lectura**: contabilidad (plan de cuentas, centros de costo, asientos), documentos de venta y compra (con cobros y retenciones), bancos y personas (+ inventario si aplica). **Sin** token de punto de venta ni permisos de escritura | Cada key da acceso a una sola empresa; solo vamos a leer |
| 4 | Si algo de lo pedido no aplica: que nos **corrijan, orienten y compartan documentación actualizada** (no se pide ambiente de pruebas: se consume la API directamente) | La doc pública está desactualizada; preferimos su guía |
| 5 | Confirmar que **no hay restricción por IP** | Power BI actualiza desde la nube de Microsoft, con IPs variables |
| 6 | ¿Las keys **vencen**? ¿Cómo se **rotan y revocan**? | Continuidad y seguridad |

### B3. Límites (críticos: cada actualización de Power BI consulta la API directamente)
| # | Pedido / pregunta | Por qué |
|---|---|---|
| 7 | Límite de solicitudes por minuto/hora/día y **concurrencia** permitida; qué respuesta da al superarlo | Diseñar el ritmo de las consultas |
| 8 | **Tamaño de página máximo y por defecto** (documentos: `result_size`; asientos v2: `page`/`page_size`) | Define cuántas llamadas y cuánto dura cada actualización |
| 9 | Tiempo máximo de respuesta y **horario recomendado** para consultas grandes | Programar las actualizaciones |
| 10 | **Documentación oficial de la API v2** y vigencia de la v1 | La doc pública es de la v1 y está desactualizada (2022) |

### B4. Datos para los tableros
| # | Pedido / pregunta | Por qué |
|---|---|---|
| 11 | ¿Existe (o pueden habilitar) un endpoint de **saldos por cuenta / balance de comprobación** a una fecha? | Sin él, los saldos se calculan leyendo **todos** los asientos históricos |
| 12 | ¿El listado de **asientos v2** incluye todos los orígenes (ventas, compras, bancos, nómina, inventario, manuales), todos los años y el **asiento de apertura**? ¿Cómo aparecen los **anulados**? ¿Se obtiene número y origen del asiento? | Base de todos los estados financieros |
| 13 | ¿Son confiables los filtros de fecha (`fecha_inicial`/`fecha_final` en asientos; `fecha_modificacion` en documentos)? | Permiten actualizar solo lo reciente (actualización incremental) |
| 14 | ¿Se pueden filtrar documentos por **estado o saldo pendiente** (solo por cobrar/pagar)? | Mantener la cartera al día sin releer todo el histórico |
| 15 | Plan de cuentas: ¿cómo obtener **cuenta padre y nivel**? | Jerarquía de los estados financieros |
| 16 | Con IVA 15%, ¿`subtotal_12` es la base gravada? | El nombre del campo viene de cuando el IVA era 12% |
| 17 | ¿`empresa/parametros/` devuelve RUC y razón social? | Validar que cada key es de la empresa correcta |

### B5. Soporte
| # | Pedido / pregunta | Por qué |
|---|---|---|
| 18 | Contacto técnico para integraciones y tiempos de respuesta | Resolver incidencias |

## C. Correo sugerido (lo envía la firma a Siigo Contífico)
> Reemplazar lo que está entre corchetes. Adjuntar el anexo técnico (parte D).

**Asunto:** Habilitación de API (solo lectura) para reportería de nuestras empresas

Estimado equipo de Siigo Contífico:

Somos [FIRMA], RUC [RUC], usuarios de Contífico con [PLAN]. Vamos a implementar reportería de gestión en Power BI conectada a la API de Contífico, en modalidad de solo lectura, para las empresas que administramos: [LISTA DE RUC / RAZÓN SOCIAL].

Les solicitamos:
1. Indicarnos qué se requiere para habilitar la API en esas empresas (plan o complemento), su costo por empresa y si existe una modalidad multiempresa o precio por volumen para contadores. Confirmarnos también si hay costos por número de llamadas o límites de consumo, y qué significa "API Key (1)" frente a "API Key (Ilimitado)".
2. Emitir una API key de solo lectura para cada una de esas empresas, con acceso a contabilidad (plan de cuentas, centros de costo y asientos), documentos de venta y compra (con cobros y retenciones), bancos y personas. No requerimos permisos de escritura ni token de punto de venta.
3. Si alguno de estos puntos no se ajusta al funcionamiento actual de la API o de sus planes, corregirnos, orientarnos y compartirnos la documentación actualizada.
4. Responder las consultas técnicas del anexo, idealmente con un contacto técnico de su equipo.

Quedamos atentos.

Saludos cordiales,
[NOMBRE] · [CARGO] · [TELÉFONO]

## D. Anexo técnico (para el equipo técnico del proveedor)
**Integración de solo lectura con la API de Contífico.**

1. **Restricción por IP:** ¿aplica? Las consultas se realizarán desde servicios en la nube, con IPs variables.
2. **Keys:** vigencia, rotación y revocación.
3. **Límites:** solicitudes por minuto/hora/día, concurrencia permitida y respuesta al superarlos.
4. **Paginación:** tamaño por defecto y máximo en documentos (`result_size`) y en asientos v2 (`page` / `page_size`).
5. **Tiempos:** respuesta máxima y horario recomendado para consultas de alto volumen.
6. **Documentación:** documentación oficial vigente de la API v2 y planes de vigencia de la v1.
7. **Saldos:** ¿existe o puede habilitarse un endpoint de saldos por cuenta o balance de comprobación a una fecha?
8. **Asientos** (`GET /api/v2/contabilidad/asiento/`): ¿incluye asientos de todos los módulos (ventas, compras, bancos, inventario, nómina, manuales), de todos los años y el de apertura? ¿Cómo se identifican anulados o eliminados? ¿Es posible obtener número de asiento, origen y documento relacionado?
9. **Filtros de fecha:** comportamiento exacto de `fecha_inicial`/`fecha_final` (asientos) y `fecha_modificacion` (documentos v2): ¿fecha exacta o "desde"? ¿Registrar un cobro actualiza la `fecha_modificacion` del documento?
10. **Documentos pendientes:** ¿se puede filtrar por estado o por saldo pendiente?
11. **Plan de cuentas:** ¿cómo obtener cuenta padre y nivel?
12. **IVA:** con la tarifa de 15%, ¿`subtotal_12` contiene la base gravada? ¿Cómo se informan otras tarifas?
13. **Empresa:** ¿`GET /api/v2/empresa/parametros/` incluye RUC y razón social?
14. **Transacciones:** ¿qué información devuelve `GET /api/v1/registro/transaccion/`?

## E. Lo que ya sabemos (no hace falta preguntarlo)
- La API existe y responde (v1 y v2) en `https://api.contifico.com/sistema/api/`.
- Autenticación con header `Authorization` y la key (sin "Bearer"); **una key = una empresa**.
- Los asientos se listan con la v2; documentos (con cobros y retenciones), bancos, personas y productos están disponibles en v1/v2.
- Formatos, errores y paginación de documentos (`result_size`/`result_page`): ver [api-contifico.md](api-contifico.md).

## F. Registro de respuestas
| Fecha | Punto | Respuesta | Impacto en el proyecto |
|---|---|---|---|
| | | | |

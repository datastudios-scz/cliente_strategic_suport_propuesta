# Modelo de datos y tableros propuestos

> Última actualización: 2026-11-13 · Estado: **borrador** (se ajusta con datos reales).

## 1. Principios
- Esquema estrella; **clave compuesta (`empresa_id`, `id`)** en todas las tablas (no asumir que los IDs de Contífico son únicos entre empresas ❓).
- Fechas `dd/mm/yyyy` → tipo fecha; importes texto → decimal (`en-US`).
- Un único modelo multiempresa con dimensión Empresa (+ RLS si acceden usuarios de las empresas).
- Minimizar datos personales: en hechos solo `persona_id`.

> Nombres: aquí se usan nombres conceptuales (FactAsientoLinea, DimCuenta…). En el POC, las plantillas de la skill `powerbi-contifico` crean las tablas `AsientoLineas`, `PlanCuentas` y `Documentos`.

## 2. Dimensiones
| Tabla | Fuente | Campos clave | Notas |
|---|---|---|---|
| DimEmpresa | Catálogo de empresas (sistema satélite) + `empresa/parametros/` | empresa_id, RUC, razón social, alias | Sin keys |
| DimFecha | Generada | fecha, año, mes, trimestre | Año fiscal = calendario en Ecuador |
| DimCuenta | `cuenta-contable` | cuenta_id, código, nombre, tipo (G/C), nivel, código padre, niveles 1..n, **naturaleza** (deudora/acreedora), **grupo EEFF** | Jerarquía derivada del código. Grupo EEFF por primer dígito (1 Activo, 2 Pasivo, 3 Patrimonio, 4 Ingresos, 5 Costos y gastos…) — **validar por empresa** |
| DimCentroCosto | `centro-costo` | id, código, nombre, padre, tipo, estado | Jerarquía por `padre_id` |
| DimPersona | `persona` | id, nombre/razón social, roles, categoría, días de crédito, cupo | Identificación enmascarada o excluida |
| DimProducto | `producto` + `categoria` + `marca` | id, código, nombre, tipo, categoría, marca | |
| DimCuentaBancaria | `banco/cuenta` | id, nombre, banco, tipo, cuenta contable | |
| DimBodega | `bodega` | id, código, nombre | |
| DimTipoDocumento | Estática | FAC, NCT, LQC, NVE, PRE, COT, OCV, DNA + signo | NCT resta en ventas |

## 3. Hechos
| Tabla | Grano | Fuente | Medidas base |
|---|---|---|---|
| FactAsientoLinea | Línea de asiento | v2 `asiento.detalles[]` | debe, haber, **valor firmado** (D +, H −) |
| FactDocumento | Documento | `documento` | subtotal 0%, subtotal gravado, IVA, ICE, total, saldo |
| FactDocumentoLinea | Línea de documento | `documento.detalles[]` | cantidad, precio, descuento, bases, IVA |
| FactCobroPago | Cobro/pago | `documento.cobros[]` | monto, forma, fecha, cuenta bancaria |
| FactRetencion | Retención | v2 `documento.retenciones[]` | base, %, valor, código SRI, período fiscal |
| FactMovBancoLinea | Línea de movimiento | `banco/movimiento` | monto con signo (I +, E −) |
| FactMovInventarioLinea | Línea de movimiento | v2 `movimiento-inventario` | cantidad, precio, costo promedio |
| FactStock (opcional) | Producto × bodega × fecha de corte | `producto/{id}/stock/` | cantidad |

## 4. Reglas de negocio iniciales (validar con la firma)
- **Saldo contable** de una cuenta a la fecha F = Σ valor firmado de líneas con fecha ≤ F (requiere histórico completo o asiento de apertura).
- **Resultado del período** = Σ valor firmado de cuentas de ingresos, costos y gastos del período (para presentar, invertir el signo de las cuentas acreedoras).
- **Ventas netas** = FAC + NVE − NCT con `tipo_registro = CLI`, excluyendo anulados (`anulado = true` o `estado = A`).
- **Compras** = FAC/LQC con `tipo_registro = PRO`.
- **Cartera (CxC)** = Σ `saldo` de documentos CLI con saldo > 0. Tramos por días desde `fecha_vencimiento` a la fecha de corte: por vencer, 1–30, 31–60, 61–90, 91–180, > 180. Ojo: `saldo` es una **foto al momento de la extracción**; para cartera histórica hay que reconstruir con cobros fechados.
- **CxP** = ídem con PRO.
- **IVA**: débito (ventas) vs crédito (compras) por período; retenciones de renta e IVA por código SRI.

## 5. Medidas DAX (esqueleto)
```DAX
Valor Contable = SUM ( FactAsientoLinea[ValorFirmado] )

Saldo a la Fecha =
VAR _fin = MAX ( DimFecha[Fecha] )
RETURN
    CALCULATE ( [Valor Contable], REMOVEFILTERS ( DimFecha ), DimFecha[Fecha] <= _fin )

Resultado del Periodo =
    - CALCULATE ( [Valor Contable], DimCuenta[GrupoEEFF] IN { "Ingresos", "Costos", "Gastos" } )

Ventas Netas =
    SUMX (
        FILTER ( FactDocumento, FactDocumento[TipoRegistro] = "CLI" && NOT FactDocumento[Anulado] ),
        FactDocumento[SubtotalSinImpuestos] * RELATED ( DimTipoDocumento[Signo] )
    )

Cartera Vencida =
VAR _corte = MAX ( DimFecha[Fecha] )
RETURN
    CALCULATE (
        SUM ( FactDocumento[Saldo] ),
        FactDocumento[TipoRegistro] = "CLI",
        FactDocumento[Saldo] > 0,
        FactDocumento[FechaVencimiento] < _corte
    )
```
(Medidas completas y patrones en el skill `powerbi-contifico`.)

## 6. Tableros propuestos
| # | Tablero | Contenido | Depende de | Fuente |
|---|---|---|---|---|
| 1 | Resumen ejecutivo por empresa | Ventas, utilidad, liquidez, cartera vencida, caja | asientos, documentos, bancos | ❓ asientos v2 |
| 2 | Estado de Resultados | Mensual, acumulado, vs año anterior, % vertical | asientos + plan de cuentas | ❓ |
| 3 | Balance General | Activo, pasivo, patrimonio a la fecha; índices | asientos (histórico completo) | ❓ |
| 4 | Cartera por cobrar | Tramos de vencimiento, top deudores, DSO, cobros | documentos CLI + cobros | 📄 |
| 5 | Cuentas por pagar | Tramos, vencimientos próximos | documentos PRO | 📄 |
| 6 | Ventas | Cliente, producto, vendedor, categoría | documentos + detalle | 📄 |
| 7 | Bancos y flujo | Ingresos/egresos por cuenta bancaria | movimientos bancarios | 📄 |
| 8 | Tributario | IVA ventas/compras, retenciones | documentos v2 | 📄 |
| 9 | Panel de la firma | Todas las empresas: estado de carga, alertas, KPIs comparados | todo | — |

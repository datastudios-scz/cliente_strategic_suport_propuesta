# Arquitectura

> Última actualización: 2026-11-13 (sesión 2) · Estado: **definida a alto nivel** por datastudio.es.

## 1. Decisión vigente
- **Conexión directa Power BI → API de Contífico**, una por empresa (una API key cada una).
- **Sin Fabric y sin base de datos intermedia**: no se replica Contífico en otro almacén. (Un modelo semántico en modo Import guarda internamente una copia de los datos dentro del servicio Power BI; contra una API REST no existe DirectQuery.)
- **Sistemas satélites** para la información que hoy está en Excel: fuentes fijas y estructuradas que se combinan con la API en el modelo.
- **Publicación con PortalBI** (solución de datastudio.es): una licencia para empezar, escalar después.

## 2. Esquema
```mermaid
flowchart LR
  subgraph CT["Siigo Contífico (1 API key por empresa)"]
    E1[Empresa 1]
    E2[Empresa 2]
    EN[Empresa N]
  end
  SAT[(Sistemas satélites<br/>datos hoy en Excel)]
  PQ[Power Query<br/>paginación + ventanas de fecha]
  SM[Modelo semántico<br/>Import + actualización incremental]
  PB[PortalBI]
  E1 -->|HTTPS, solo lectura| PQ
  E2 --> PQ
  EN --> PQ
  SAT --> PQ
  PQ --> SM --> PB
```

## 3. Cómo se resuelve sin capa ETL
| Necesidad | Solución con conexión directa |
|---|---|
| No descargar todo el histórico en cada actualización | **Actualización incremental de Power BI**: `RangeStart`/`RangeEnd` → `fecha_inicial`/`fecha_final` de asientos y documentos; solo se refrescan las particiones recientes y el histórico queda en el modelo. Requiere filtros de fecha confiables (pregunta B13 al proveedor). Disponible con licencia Pro |
| Saldos y estados financieros | Calculados en el modelo desde los asientos (histórico en particiones), salvo que el proveedor ofrezca un endpoint de saldos (pregunta B11) |
| Cartera al día | Consulta aparte, no incremental, de documentos recientes con saldo (los cobros cambian el saldo de documentos viejos que la actualización incremental no vuelve a leer); ideal: filtro por saldo pendiente (pregunta B14) ❓ |
| Ritmo y reintentos | Ventanas mensuales, páginas moderadas, `ManualStatusHandling`; pausas con `Function.InvokeAfter` si el proveedor fija límites |
| Varias empresas | Catálogo de empresas (sistema satélite, **sin keys**) + una función que recorre todas; columna empresa en todas las tablas; filtro por empresa en PortalBI |
| Datos que no están en Contífico | Sistemas satélites |

## 4. Restricciones del servicio Power BI
- Pro: 8 actualizaciones programadas al día y **2 h máximo por actualización**; PPU/Premium: 48 y 5 h. Revisar según la licencia que use PortalBI.
- El servicio actualiza **desde la nube de Microsoft**: si el proveedor restringiera por IP haría falta un gateway con IP fija (pregunta B5).
- Origen de datos refrescable: URL base fija + `RelativePath`/`Query`; credencial **Anónima** + **"Omitir prueba de conexión"**.
- Keys como parámetros del modelo: visibles para quien administra el modelo → acceso restringido ([seguridad.md](seguridad.md)).
- Si una actualización falla, el modelo conserva los datos de la última actualización exitosa.

## 5. Sistemas satélites (ideas iniciales, a definir con el cliente)
- **Mapeo del plan de cuentas** de cada empresa a una estructura estándar de estados financieros (clave para comparar empresas).
- Presupuestos y metas por empresa y mes.
- Datos maestros que no existen en Contífico (segmentos, responsables, clasificaciones).
- **Catálogo de empresas** del portal (alias, RUC, estado, año de inicio del histórico), sin las keys.

## 6. Opciones descartadas (2026-11-13)
- ETL con base intermedia (Python + SQL) y Microsoft Fabric: descartadas por decisión de datastudio.es (no almacenar datos fuera del modelo, sin costos de capacidad). Se reconsiderarían solo si los límites de la API impiden actualizar directo.

## 7. Controles de calidad en el modelo
- Medida de descuadre (Debe − Haber) = 0 por asiento y por día.
- Balance de comprobación de un mes = reporte de Contífico (al inicio y tras cambios).
- Ventas y cartera del mes = reportes de Contífico con los mismos filtros.
- Cuentas usadas en asientos existen en el plan de cuentas.

# Registro de riesgos

> Última actualización: 2026-11-13 (sesión 2) · Escala: Alta / Media / Baja.

| ID | Riesgo | Prob. | Impacto | Mitigación | Estado |
|---|---|---|---|---|---|
| R01 | Las empresas no tienen API en su plan (Plan Contador / Facturación Electrónica / Esencial) → costo de complemento o cambio de plan por empresa | Alta | Alto | Preguntas B1 al proveedor; reflejar el costo en la cotización; empezar con 1 piloto | Abierto |
| R02 | La v2 no está documentada oficialmente en público → cambios sin aviso | Media | Alto | Pedir doc oficial v2 y aviso de cambios; validar esquema en el modelo | Abierto |
| R03 | Límites de uso desconocidos → bloqueos o timeouts | Media | Alto | Ventanas, páginas moderadas, pausas; preguntas B7–B9 | Abierto |
| R04 | Documentación v1 desactualizada (IVA, rutas, campos) | Alta | Medio | Probar todo con datos reales ([plan-pruebas-api.md](plan-pruebas-api.md)) | Abierto |
| R05 | Asientos sin filtro de modificación ni marca de anulados → diferencias en meses antiguos | Media | Alto | Actualización completa periódica; conciliar con el balance de Contífico | Abierto |
| R06 | Gestión de N API keys (fugas, rotación, bajas) | Media | Alto | Parámetros con acceso restringido, inventario de keys, procedimiento de revocación | Abierto |
| R07 | Datos personales y nómina (LOPDP) | Media | Alto | Minimización, acuerdo de tratamiento con la firma, filtro por empresa en PortalBI | Abierto |
| R08 | Planes de cuentas distintos entre empresas → difícil comparar/consolidar | Alta | Medio | Mapeo en un sistema satélite | Abierto |
| R09 | Escalamiento de licencias cuando crezcan los usuarios | Media | Medio | PortalBI (1 licencia inicial); definir umbrales de escalamiento en la cotización | Abierto |
| R10 | Dependencia del proveedor (cambios de plataforma o API del Grupo Siigo) | Baja | Alto | Funciones M centralizadas para adaptar rápido | Abierto |
| R11 | Calidad de datos (asientos descuadrados, anulados, NC mal aplicadas) | Media | Medio | Medidas de control en el modelo ([arquitectura.md](arquitectura.md) §7) | Abierto |
| R12 | Sin base intermedia, la actualización depende de la API: lentitud o caída → actualización fallida; límite de 2 h en Pro | Media | Alto | Actualización incremental obligatoria; ventanas; separar modelos por grupos de empresas si hace falta; el modelo conserva la última carga buena | Abierto |
| R13 | Uso de código de terceros con credenciales reales | Baja | Alto | Solo como referencia; código propio revisado | Mitigado |
| R14 | Red de desarrollo bloquea verificación de revocación TLS (curl/git) | Alta | Bajo | `--ssl-no-revoke` / `http.sslBackend=openssl` solo en desarrollo | Mitigado |
| R15 | Restricción por IP del proveedor incompatible con la actualización desde la nube | Baja | Alto | Pregunta B5; si aplica, gateway con IP fija | Abierto |
| R16 | Cartera desactualizada: cobros sobre documentos antiguos no entran en particiones incrementales | Media | Medio | Tabla de cartera no incremental; filtro por saldo pendiente si existe (B14) | Abierto |
| R17 | Primera carga histórica de muchas empresas excede el tiempo de actualización | Media | Medio | Cargar por empresa o por tandas; publicar empresas de forma escalonada | Abierto |

# Seguridad y protección de datos

> Última actualización: 2026-11-13

## 1. Reglas de oro
1. **Nunca** escribir una API key en código, archivos `.pq`, PBIX que se envíen o compartan, repositorios, correos, chats, capturas, archivos de `/docs` ni en la memoria de Claude. En producción las keys viven solo como parámetros del modelo en el servicio, con acceso restringido.
2. **Solo lectura**: pedir keys sin permisos de escritura y sin token POS; no usar `POST/PUT/PATCH/DELETE`.
3. **Una key por empresa**, inventariada (empresa, fecha de emisión, responsable, dónde se guarda, próxima rotación).
4. **Mínimo dato necesario**: no extraer nómina, `sueldo` (persona v2), números de tarjeta ni contactos si no se usan.
5. Los datos de una empresa **nunca** visibles para otra (RLS + pruebas).

## 2. Custodia de las API keys
| Entorno | Dónde guardar | Cómo se usa |
|---|---|---|
| Pruebas | Variable de entorno de usuario: `CONTIFICO_API_KEY` o una por empresa `CONTIFICO_API_KEY_<ALIAS>` | `contifico_probe.py` la lee del entorno; **nunca** como argumento (queda en el historial) |
| Desarrollo en Desktop | Parámetro del PBIX en la máquina del desarrollador | No enviar el PBIX con keys; vaciar los parámetros antes de compartir el archivo |
| Producción (conexión directa) | **Parámetros del modelo semántico** en el servicio, uno por empresa, visibles solo para quien administra el modelo / PortalBI | Alternativa más segura: conector personalizado (Power Query SDK) con autenticación tipo *Key*: la key queda en el almacén de credenciales de Power BI y no en el modelo, pero requiere gateway. El tipo de credencial "Web API" de Power BI no sirve: envía la key como parámetro de URL, y Contífico la exige en el header |

Definir una variable de entorno de usuario en Windows sin que quede en el historial de comandos: Configuración → Sistema → Información → Configuración avanzada → Variables de entorno.

- **Rotación**: al menos anual y de inmediato si alguien con acceso deja el proyecto.
- **Revocación**: solo la hace soporte de Contífico → tener contacto y procedimiento documentados ([solicitud-proveedor.md](solicitud-proveedor.md) B2).
- **Si una key se filtra**: (1) pedir revocación inmediata; (2) emitir una nueva; (3) asumir expuesto todo lo legible de esa empresa; (4) informar a la firma y a la empresa afectada.

## 3. Transporte y registros
- Solo HTTPS (el servidor aplica HSTS ✅). La key viaja en `Authorization` sin cifrado adicional → no usar proxies que registren cabeceras.
- **Logs**: nunca cabeceras; registrar endpoint, filtros, estado HTTP, filas y tiempos.
- CORS abierto (`*`): jamás llamar a la API desde JavaScript de un portal con la key.
- En esta red, `curl` de Windows falla por revocación de certificados: `--ssl-no-revoke` solo para pruebas manuales; **nunca** desactivar la validación de certificados (`-k`/`verify=False`).

## 4. Protección de datos personales (Ecuador)
- Marco: **Ley Orgánica de Protección de Datos Personales (LOPDP)**, publicada el 26-may-2021; régimen sancionatorio vigente desde mayo de 2023; reglamento general emitido en 2023. **Validar alcance con un asesor legal.**
- Roles probables (a validar): cada empresa = **responsable** del tratamiento; la firma contable = **encargada**; nosotros = **sub-encargados** → acuerdo de confidencialidad y de encargo de tratamiento con la firma.
- Datos personales en la API: cédula/RUC de personas naturales, nombres, emails, teléfonos, direcciones, placas, sueldos (persona v2 y roles de pago).
- Medidas: minimización de columnas, seudonimización en hechos (`persona_id`), retención definida, acceso por rol, borrado al terminar el contrato.

## 5. Power BI
- Workspaces separados por ambiente; rol mínimo (Viewer) para consumidores.
- **RLS por empresa** si acceden usuarios de las empresas; probar con "Ver como rol".
- **Prohibido "Publicar en la web"** con estos datos.
- Etiquetas de confidencialidad y restricción de exportación si el tenant lo permite.
- Invitados externos (B2B) con revisión periódica de accesos.

## 6. Código de terceros
- Los repositorios públicos estudiados (ETL, servidor MCP, clientes) se usan **solo como referencia**. No ejecutarlos con keys reales sin revisar el código. El servidor MCP comunitario expone herramientas de **escritura** (crear facturas y cobros) → no conectarlo a empresas reales.

## 7. Checklist antes de producción
- [ ] Acuerdo de confidencialidad / encargo de tratamiento firmado
- [ ] Keys de solo lectura emitidas y cargadas como parámetros con acceso restringido
- [ ] Inventario de keys y procedimiento de rotación/revocación
- [ ] RLS probado por empresa
- [ ] Revisión de código: logs sin secretos
- [ ] Columnas con datos personales minimizadas
- [ ] Retención y respaldo de datos definidos

# Propuesta comercial (web)

> Publicada: 2026-11-14 · URL: https://datastudios-scz.github.io/cliente_strategic_suport/
> Repo: https://github.com/datastudios-scz/cliente_strategic_suport (público: el plan gratuito no permite Pages en repos privados) · Código local: la raíz del repositorio
> Cliente: **Strategic & Support** (contacto: Gustavo, dueño) · Presenta: dataStudio

## Estructura (15 diapositivas)
Portada → Objetivo (Power BI + sistemas satélite) → Así se conecta todo (diagrama animado) → Reto 1 API Contífico → Reto 2 Excel/Sheets a la nube → Reto 3 Portal BI + IA → Hoja de ruta (5 etapas) → Etapa 1 API → Etapa 2 sistemas satélite → Etapa 3 tablero unificado → Etapa 4 documentación → Etapa 5 Portal BI + IA → Resumen → Forma de pago (con recibo de ejemplo) → Próximos pasos y contacto.

## Cotización (tarifa USD 15/h)
| Etapa | Horas | USD | Nota |
|---|---|---|---|
| 1. Conexión a la API (documentación y pruebas, exploración de datos, parametrización) | 14 | 210 | 4+4+6 h. Ajustada 2026-11-14: el consultor la vio inflada; la actualización programada y la validación de cifras pasaron a la etapa 2 sin horas extra |
| 2. Sistemas satélite modulares | por horas + por definir | — | 2a levantamiento y definición del alcance: se cobra por horas (USD 15/h) y entrega documento de alcance + cotización; 2b desarrollo: se aprueba por escrito. Definir el alcance es trabajo cobrable (pedido del consultor, 2026-11-15) |
| 3. Tablero unificado con KPIs (todas las fuentes) | 37 | 555 | KPIs 3 + modelado 8 + DAX (medidas, cálculos, parámetros, agrupaciones, descripciones) 16 + páginas 10. Sin filas de acceso por cliente (va en el portal) ni validación/publicación. Entregable sin KPIs supuestos: se definen con Gustavo (2026-11-15) |
| 4. Documentación (técnica, diccionario, manual) | 16 | 240 | 6+6+4 h; sin sesión de capacitación (el consultor la considera igual al manual) |
| **Total desarrollo sin etapa 2** | **67** | **1005** | (antes 96 h / USD 1440, 122 h / USD 1830 y 148 h / USD 2220) |
| 5. Portal BI + IA | — | 60/mes | usuarios ilimitados; el portal es de dataStudio, se configura con la licencia Pro del cliente en entorno privado |

No incluye: licencia Power BI Pro, costo de habilitación de API del proveedor contable (si aplica), consumo del proveedor de IA.

**Forma de pago (diapositiva propia, 2026-11-15):** pago **por etapa finalizada y entregada**, mediante enlace a billetera móvil; montos **netos, sin descuentos ni retenciones** (el consultor debe recibir lo cotizado completo); dataStudio **no emite factura**; impuestos, retenciones y sustento tributario en Ecuador por cuenta del cliente. Por cada etapa se entrega un **recibo** diseñado por dataStudio (no es factura; ejemplo en la diapositiva 14). Portal BI + IA: pago mensual con su recibo. Pendiente: vigencia de la propuesta y documento de aceptación.

## Diseño
- Marca dataStudio (de datastudio.es): abismo `#001720`, petróleo `#00394e`, verde `#037a70`, verde claro `#4dcfc1`, salvia `#ced9bd`, papel `#f4f7ef`; Poppins + DM Mono. Logo del cliente en portada y dentro del mock del portal; rojo del cliente `#b3262b` solo en los números de los 3 retos.
- Idea visual: los cubos del logo del cliente convertidos en barras de datos isométricas (portada). Animaciones: diagramas que se dibujan con partículas de datos, Excel que convergen en la nube, chat de IA que escribe, contadores en los totales.
- Navegación: flechas, botones, deslizar, rueda; enlaces directos por diapositiva (`#8` = etapa 1). `noindex` para buscadores. Respeta "reducir movimiento" e imprime una diapositiva por página.

## Cómo actualizar
Editar `index.html` (raíz del repo) → `git commit` → `git push` (remoto con usuario `datastudios-scz`; identidad local datastudio.scz@gmail.com). Pages se republica solo en ~1 minuto.

## Aprendizajes técnicos
- Edge headless (`--screenshot --virtual-time-budget`) sirve para revisar diapositivas; `requestAnimationFrame` congela la captura → usar `setTimeout` en contadores.
- En este equipo hay dos cuentas GitHub en el Git Credential Manager: usar `https://datastudios-scz@github.com/...` para no disparar el selector interactivo.

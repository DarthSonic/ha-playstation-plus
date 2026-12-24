# PlayStation Plus para Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · **Español** · [Italiano](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.it.md)

Entérate de qué juegos trae PlayStation Plus cada mes, hasta cuándo puedes conseguir los juegos mensuales y
cuándo llega un juego que esperas. Un panel listo para usar los muestra con su portada, y una búsqueda
recorre todo el catálogo de tu suscripción.

<!-- ha-marketplace:exclude-start -->
[![Abre tu instancia de Home Assistant y este repositorio en el Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Abre tu instancia de Home Assistant y configura PlayStation Plus.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)
[![Abre tu instancia de Home Assistant e importa el blueprint de notificaciones.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml)

![La vista Novedades del panel: los juegos mensuales con los días que quedan, y los juegos nuevos del catálogo de juegos y del catálogo de clásicos](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratis y de código abierto.** Si la integración te resulta útil, puedes apoyar su desarrollo, en GitHub o, sin cuenta, en Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Sin cuenta ni clave de API.** La integración lee lo que Sony muestra a todo el mundo: la PlayStation Store, playstation.com y el PlayStation Blog.
- **Para tu país y tu suscripción.** Essential, Extra o Premium: sensores, calendario, notificaciones y panel muestran los juegos de tu suscripción en la Store de tu país.
- **No te pierdas ningún juego mensual.** El último día para conseguirlos es un sensor y un evento del calendario, y unos días antes llega un aviso.
- **Lista de seguimiento.** Sigue juegos desde el panel, o escribe cualquier título en la lista de tareas, aunque PlayStation Plus aún no lo tenga. Te enteras cuando se anuncia, llega o se retira.
- **Notificaciones donde quieras.** Un blueprint envía las novedades a móviles (con portada y enlace a la Store), entidades de notificación, televisores, Alexa, texto a voz, una notificación persistente o tus propias acciones.
- **Panel incluido.** Está en la barra lateral nada más configurar la integración: listas con portadas, una ventana de detalles con capturas y una búsqueda con filtros por catálogo, plataforma, género, clasificación y streaming.
- **Mejor con la integración PlayStation Network.** Si la usas, el panel gana una vista con tus trofeos, tus amigos y tu consola.
- **En cinco idiomas.** Español, inglés, alemán, francés e italiano. Las correcciones son bienvenidas en una [issue](https://github.com/DarthSonic/ha-playstation-plus/issues).

Requiere Home Assistant 2026.11 o posterior.

**¿También juegas en Xbox o PC?** [Xbox Game Pass para Home Assistant](https://github.com/DarthSonic/ha-game-pass) hace lo mismo con los juegos de Game Pass.

**¿Está caída la PlayStation Network?** [PSN Status para Home Assistant](https://github.com/DarthSonic/ha-psn-status) muestra el estado de todos los servicios de PSN y avisa de las interrupciones.

**¿Está caída la red de Xbox?** [Xbox Status para Home Assistant](https://github.com/DarthSonic/ha-xbox-status) muestra el estado de todos los servicios de Xbox y avisa de las interrupciones.

## Instalación

**Marketplace:** usa el primer botón de arriba, o abre *Ajustes → Marketplace* y añade
`https://github.com/DarthSonic/ha-playstation-plus` como repositorio personalizado del tipo *Integración*. El Marketplace pide primero
conectar una cuenta de GitHub. Después instala *PlayStation Plus* y reinicia Home Assistant.

**A mano:** copia `custom_components/playstation_plus` en la carpeta `custom_components` de tu
configuración y reinicia Home Assistant.

## Configuración

*Ajustes → Dispositivos y servicios → Añadir integración → PlayStation Plus*, o el segundo botón de arriba.

| Campo | Qué hace |
| --- | --- |
| Store (idioma y país) | Por ejemplo `es-ES` o `es-MX`. Los títulos, los precios y los juegos ofrecidos dependen de ello. |
| Tu suscripción | Essential muestra los juegos mensuales, Extra añade el catálogo de juegos y Premium también el catálogo de clásicos. Sony no indica a la integración qué suscripción tienes, así que la eliges tú. |

*Configurar* en la página de la integración cambia la suscripción y estos valores:

| Opción | Valor inicial | Qué hace |
| --- | --- | --- |
| Juegos nuevos de las últimas semanas | 5 | Durante cuánto tiempo un juego cuenta como nuevo o como retirado. |
| Comprobar cada | 6 h | Horas entre dos comprobaciones. |
| Panel en la barra lateral | activado | Muestra el panel listo para usar. |

## Entidades

| Entidad | Muestra |
| --- | --- |
| *Juegos mensuales* | Los juegos mensuales que puedes conseguir ahora |
| *Fecha límite para conseguirlos* | El último día para ello; `estimated` es verdadero si Sony no lo ha indicado |
| *Juegos nuevos* ¹ | Los juegos que llegaron al catálogo de juegos o al de clásicos en las últimas semanas |
| *Próximamente* | Los juegos anunciados que aún no están |
| *Próxima llegada* | El día de los próximos juegos anunciados |
| *Juegos retirados* ¹ | Los juegos que han salido de los catálogos en las últimas semanas |
| *Tamaño del catálogo* ¹ | Los juegos de los catálogos de tu suscripción |
| *Juegos en seguimiento* | Los juegos de tu lista de seguimiento y su situación |
| *Lista de seguimiento (lista de tareas)* | Añade un título, márcalo o quítalo |
| *Calendario* | Llegadas y fechas límite como eventos de todo el día |
| *Novedades (evento)* | Comunica `monthly`, `added`, `announced`, `removed`, `deadline` o `watchlist` |
| *Aviso para conseguirlos: días antes (número)* | Cuándo llega el aviso; 0 no envía ninguno |

¹ Solo con Extra o Premium. Las listas están en el atributo `games`, cada juego con `title`, `image`, `url`,
`date`, `until`, `genres`, `platforms`, `rating` y más. No se guardan en la base de datos del recorder.

La primera comprobación tras la configuración solo aprende las listas; las novedades llegan a partir de la segunda.

## Conviene saber

- **Sony no avisa de las salidas.** Los juegos del catálogo se van sin un aviso que la integración pueda leer, así que no hay un «se va pronto» para ellos. Aparecen en *Juegos retirados* cuando faltan en la Store en dos comprobaciones seguidas.
- **Las fechas pueden variar según el país.** Los anuncios vienen del PlayStation Blog, que desde junio de 2026 da sus fechas para Estados Unidos, el Reino Unido y Japón. Si un juego está disponible se lee siempre en la Store de tu país.
- **Fechas límite estimadas.** Si el blog no indica el último día de los juegos mensuales, la integración toma el día anterior al primer martes del mes siguiente y lo marca como estimación.
- **El streaming necesita Premium** y no se ofrece en todos los países.
- **Las interfaces no están documentadas.** Sony puede cambiarlas en cualquier momento. Las entidades conservan entonces su último contenido y el registro indica el fallo, hasta una actualización de la integración.

## Notificaciones

Importa el blueprint con el tercer botón de arriba, o en *Ajustes → Automatizaciones y escenas → Blueprints* con
esta dirección:

```
https://github.com/DarthSonic/ha-playstation-plus/blob/main/blueprints/automation/playstation_plus/playstation_plus_news.yaml
```

Crea una automatización a partir de él, elige los tipos de novedades y los destinos que quieras, y el idioma de
los mensajes. *Ejecutar* en el editor de automatizaciones envía un mensaje de prueba.

Sin el blueprint, usa tú mismo la entidad de evento como disparador. Su identificador sigue el idioma que tenía
Home Assistant al configurarla:

```yaml
triggers:
  - trigger: event.received
    target:
      entity_id: event.playstation_plus_news
    options:
      event_type: [added]
actions:
  - action: notify.notify
    data:
      title: New on PlayStation Plus
      message: "{{ trigger.to_state.attributes.titles | join(', ') }}"
```

## Panel

*PlayStation Plus* aparece en la barra lateral en cuanto configuras la integración. Un clic en un juego abre sus
detalles con capturas, descripción, valoración y el botón *Seguir*.

Si en su lugar aparece *Timeout waiting for strategy element*, la página ya estaba abierta al configurar la
integración, o se cargó mientras Home Assistant arrancaba. Recárgala una vez; cierra la app y vuelve a abrirla.

![Los detalles de un juego: capturas, el botón de seguimiento, valoración, suscripción, catálogo, plataforma, editor, clasificación, precio y descripción](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/details.jpg)

![En un móvil: la lista de juegos mensuales y nuevos, y los detalles de un juego a pantalla completa](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/phone.jpg)

- **Novedades:** los juegos mensuales y lo que ha llegado a los catálogos.
- **Llegan y se van:** los juegos anunciados, tu lista de seguimiento y los juegos retirados.
- **Mi PlayStation:** solo con la [integración PlayStation Network](https://www.home-assistant.io/integrations/playstation_network/) de Home Assistant: trofeos, a qué jugáis tú y tus amigos, y tu consola. [Configúrala](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_network) y la vista aparece al recargar la página.
- **Buscar:** todos los juegos de tu suscripción con texto y filtros.

![La vista Buscar: un campo de búsqueda, el orden, los filtros con el número de juegos que mostraría cada uno, y los juegos con la suscripción que necesitan](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/search.jpg)

El pie tiene dos pequeños enlaces para apoyar el proyecto. Su *x* lo oculta durante 30 días.

Este panel no se puede editar. Para tener uno propio, desactiva *Panel en la barra lateral* en las opciones y elige
*Ajustes → Paneles → Añadir panel → PlayStation Plus* (en *Paneles de control de la comunidad*). Ese se ajusta en su
configuración en bruto. `layout: grid` muestra portadas en lugar de listas;
`my_playstation`, `search` y `sponsor` en `false` quitan una vista o el pie:

```yaml
strategy:
  type: custom:playstation-plus
  layout: grid
  my_playstation: false
```

Las listas también existen como tarjeta para cualquier panel:

```yaml
type: custom:playstation-plus-games
entity: sensor.playstation_plus_new_games
catalog: game_catalog
layout: grid
limit: 6
```

## Ayuda

¿Has encontrado un error o tienes una idea? [Abre una issue](https://github.com/DarthSonic/ha-playstation-plus/issues) y, si es un
error, adjunta los diagnósticos (*Ajustes → Dispositivos y servicios → PlayStation Plus → ⋮ →
Descargar diagnósticos*).

Si la integración te resulta útil, puedes apoyar su desarrollo a través de
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) o, sin cuenta de GitHub,
en [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Desarrollo

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

En Linux ejecuta `pytest`. `sideload.ps1` copia la integración por SSH a un Home Assistant para
probarla antes de una versión. Este README está en varios idiomas; un cambio va a todos, y
`tests/test_repo_consistency.py` falla mientras a uno le falte una sección, enlace, imagen, tabla o
bloque de código de los demás.

## Licencia

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->

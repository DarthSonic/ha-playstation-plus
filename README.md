# PlayStation Plus for Home Assistant

**English** · [Deutsch](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.it.md)

Know which games PlayStation Plus brings each month, until when you can claim the monthly games, and
when a game you wait for arrives. A ready-made dashboard shows them with their cover art, and a search
goes through the whole catalog of your plan.

<!-- ha-marketplace:exclude-start -->
[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Open your Home Assistant instance and start setting up PlayStation Plus.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)
[![Open your Home Assistant instance and import the notification blueprint.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml)

![The dashboard's New view: the monthly games with the days left to claim them, and the new games of the Game Catalog and the Classics Catalog](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/dashboard.jpg)

> [!TIP]
> **Free and open source.** If the integration is useful to you, you can support its development, on GitHub or, without an account, on Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **No account, no API key.** The integration reads what Sony shows everyone: the PlayStation Store, playstation.com and the PlayStation Blog.
- **For your country and plan.** Essential, Extra or Premium: sensors, calendar, notifications and dashboard show the games of the plan you have, from the store of your country.
- **Never miss a monthly game.** The last day to claim them is a sensor and a calendar entry, and a reminder comes a few days before.
- **Watchlist.** Watch games from the dashboard, or type any title into the to-do list, also one PlayStation Plus does not have yet. You hear when it is announced, arrives or is removed.
- **Notifications anywhere.** A blueprint sends news to phones (with cover and store link), notify entities, TVs, Alexa, text-to-speech, a persistent notification or your own actions.
- **Dashboard included.** It is in the sidebar right after the setup: lists with covers, a details dialog with screenshots, and a search with filters for catalog, platform, genre, age rating and streaming.
- **Better with the PlayStation Network integration.** If you use it, the dashboard gets a view with your trophies, your friends and your console.
- **In five languages.** English, German, French, Spanish and Italian. Corrections are welcome in an [issue](https://github.com/DarthSonic/ha-playstation-plus/issues).

Requires Home Assistant 2026.11 or later.

**Also on Xbox or PC?** [Xbox Game Pass for Home Assistant](https://github.com/DarthSonic/ha-game-pass) does the same for the games of Game Pass.

**Is the PlayStation Network down?** [PSN Status for Home Assistant](https://github.com/DarthSonic/ha-psn-status) shows the status of every PSN service and reports outages.

**Is the Xbox network down?** [Xbox Status for Home Assistant](https://github.com/DarthSonic/ha-xbox-status) shows the status of every Xbox service and reports outages.

## Installation

**Marketplace:** use the first button above, or open *Settings → Marketplace* and add
`https://github.com/DarthSonic/ha-playstation-plus` as a custom repository of the type *Integration*. The Marketplace asks you to
connect a GitHub account first. Then install *PlayStation Plus* and restart Home Assistant.

**Manual:** copy `custom_components/playstation_plus` into the `custom_components` folder of your
configuration and restart Home Assistant.

## Setup

*Settings → Devices & services → Add integration → PlayStation Plus*, or the second button above.

| Field | What it does |
| --- | --- |
| Store (language and country) | Like `en-GB` or `de-DE`. Titles, prices and the games on offer depend on it. |
| Your plan | Essential shows the monthly games, Extra adds the Game Catalog, Premium also the Classics Catalog. Sony does not tell the integration which plan you have, so choose it yourself. |

*Configure* on the integration's page changes the plan and these:

| Option | Default | What it does |
| --- | --- | --- |
| New games of the last weeks | 5 | How long a game counts as new, or as removed. |
| Check every | 6 h | Hours between two checks. |
| Dashboard in the sidebar | on | Shows the ready-made dashboard. |

## Entities

| Entity | Shows |
| --- | --- |
| *Monthly games* | The monthly games you can claim now |
| *Claim deadline* | The last day to claim them; `estimated` is true when Sony has not named it |
| *New games* ¹ | Games that joined the Game Catalog or the Classics Catalog in the last weeks |
| *Coming soon* | Announced games that are not there yet |
| *Next arrival* | The day of the next announced games |
| *Removed games* ¹ | Games that have left the catalogs in the last weeks |
| *Catalog size* ¹ | Games in the catalogs of your plan |
| *Watched games* | The games on your watchlist and how they stand |
| *Watchlist (to-do list)* | Add a title, tick it off or remove it |
| *Schedule (calendar)* | Arrivals and claim deadlines as all-day events |
| *News (event)* | Fires `monthly`, `added`, `announced`, `removed`, `deadline` or `watchlist` |
| *Claim reminder: days before (number)* | When the reminder comes; 0 sends none |

¹ Only with Extra or Premium. The lists are in the attribute `games`, each game with `title`, `image`, `url`,
`date`, `until`, `genres`, `platforms`, `rating` and more. They are not written to the recorder database.

The first check after setup only learns the lists; news comes from the second one on.

## Good to know

- **Sony names no departures.** Catalog games leave without a notice the integration could read, so there is no “leaving soon” for them. They show up under *Removed games* once they are missing from the store in two checks in a row.
- **Dates can differ by country.** Announcements come from the PlayStation Blog, which since June 2026 gives its dates for the US, the UK and Japan. Whether a game is there is always read from the store of your country.
- **Estimated deadlines.** If the blog does not name the last day of the monthly games, the integration takes the day before the first Tuesday of the next month and marks it as estimated.
- **Streaming needs Premium** and is not offered in every country.
- **The interfaces are not documented.** Sony can change them at any time. The entities then keep their last content, and the log says what failed, until an update of the integration.

## Notifications

Import the blueprint with the third button above, or under *Settings → Automations & scenes → Blueprints*
with this address:

```
https://github.com/DarthSonic/ha-playstation-plus/blob/main/blueprints/automation/playstation_plus/playstation_plus_news.yaml
```

Then create an automation from it, choose the kinds of news and any mix of targets, and pick the language
of the messages. *Run* in the automation editor sends a test message.

Without the blueprint, trigger on the event entity yourself:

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

## Dashboard

*PlayStation Plus* appears in the sidebar as soon as the integration is set up. A click on a game opens its
details with screenshots, description, rating and the button *Watch*.

If it says *Timeout waiting for strategy element* instead, the page was already open when the integration was
set up, or it loaded while Home Assistant was still starting. Reload it once; close and reopen the app.

![The details of a game: screenshots, the Watch button, rating, plan, catalog, platform, publisher, age rating, price and description](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/details.jpg)

![On a phone: the list of monthly and new games, and the details of one game filling the screen](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/phone.jpg)

- **New:** the monthly games and what joined the catalogs.
- **Coming & going:** announced games, your watchlist and removed games.
- **My PlayStation:** only with the [PlayStation Network integration](https://www.home-assistant.io/integrations/playstation_network/) of Home Assistant: trophies, what you and your friends play, and your console. [Set it up](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_network), and the view appears after a reload of the page.
- **Search:** all games of your plan with text and filters.

![The Search view: a search box, the sort order, filters with the number of games each would show, and the games with the plan they need](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/search.jpg)

The footer has two small links to support the project. Its *x* hides it for 30 days.

This dashboard cannot be edited. For one of your own, turn off *Dashboard in the sidebar* in the options, then
choose *Settings → Dashboards → Add dashboard → PlayStation Plus* (under *Community dashboards*). You adjust it in
its raw configuration. `layout: grid` shows covers instead of lists;
`my_playstation`, `search` and `sponsor` set to `false` leave a view or the footer out:

```yaml
strategy:
  type: custom:playstation-plus
  layout: grid
  my_playstation: false
```

The lists are also a card of their own for any dashboard:

```yaml
type: custom:playstation-plus-games
entity: sensor.playstation_plus_new_games
catalog: game_catalog
layout: grid
limit: 6
```

## Support

Found a bug or have an idea? [Open an issue](https://github.com/DarthSonic/ha-playstation-plus/issues) and, for a bug, attach the
diagnostics (*Settings → Devices & services → PlayStation Plus → ⋮ → Download diagnostics*).

If the integration is useful to you, you can support its development through
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) or, without a GitHub account,
on [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Development

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

On Linux run `pytest`. `sideload.ps1` copies the integration to a Home Assistant over SSH for a
test before a release. This README comes in several languages; a change goes into all of them, and `tests/test_repo_consistency.py` fails while one lacks a section, link, picture, table or code block of the others.

## License

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->

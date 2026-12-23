# PlayStation Plus für Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · **Deutsch** · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.it.md)

Shows the PlayStation Plus monthly games and the new, announced and removed games of the Game Catalog in Home Assistant.

<!-- ha-marketplace:exclude-start -->
[![Öffne deine Home-Assistant-Instanz und dieses Repository im Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Öffne deine Home-Assistant-Instanz und richte PlayStation Plus ein.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)

> [!TIP]
> **Kostenlos und Open Source.** Wenn dir die Integration nützt, kannst du ihre Entwicklung unterstützen, auf GitHub oder ohne Konto auf Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Was sie tut.** Eine Zeile je Funktion, vorn der Nutzen für den Anwender.

Braucht Home Assistant 2026.11 oder neuer.

## Installation

**Marketplace:** Nimm den ersten Knopf oben, oder öffne *Einstellungen → Marketplace* und füge
`https://github.com/DarthSonic/ha-playstation-plus` als benutzerdefiniertes Repository vom Typ *Integration* hinzu. Der Marketplace
verlangt zuerst ein verbundenes GitHub-Konto. Dann *PlayStation Plus* installieren und Home
Assistant neu starten.

**Von Hand:** Kopiere `custom_components/playstation_plus` in den Ordner `custom_components` deiner
Konfiguration und starte Home Assistant neu.

## Einrichtung

Nimm den zweiten Knopf oben, oder öffne *Einstellungen → Geräte & Dienste → Integration
hinzufügen* und wähle *PlayStation Plus*. In den Optionen des Eintrags stellst du ein, wie oft er aktualisiert.

## Entitäten

| Entität | Zeigt |
| --- | --- |
| *Anzahl* | Die Zahl der Einträge, mit den Einträgen als Attribut für Dashboard-Karten |

## Hilfe

Einen Fehler gefunden oder eine Idee? [Öffne ein Issue](https://github.com/DarthSonic/ha-playstation-plus/issues) und hänge bei einem
Fehler die Diagnose an (*Einstellungen → Geräte & Dienste → PlayStation Plus → ⋮ → Diagnose
herunterladen*).

Wenn dir die Integration nützt, kannst du ihre Entwicklung unterstützen, über
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) oder, ohne GitHub-Konto,
auf [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Entwicklung

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Unter Linux `pytest` ausführen. `sideload.ps1` kopiert die Integration für einen Test vor einem
Release per SSH auf ein Home Assistant. Diese README gibt es in mehreren Sprachen; eine Änderung
kommt in alle, und `tests/test_repo_consistency.py` schlägt fehl, solange einer ein Abschnitt, Link,
Bild, eine Tabelle oder ein Code-Block der anderen fehlt.

## Lizenz

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->

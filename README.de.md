# PlayStation Plus für Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · **Deutsch** · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.it.md)

Du weißt, welche Spiele PlayStation Plus jeden Monat bringt, bis wann du die Monatsspiele sichern kannst
und wann ein Spiel da ist, auf das du wartest. Ein fertiges Dashboard zeigt sie mit Cover, und eine Suche
geht durch den ganzen Katalog deines Abos.

<!-- ha-marketplace:exclude-start -->
[![Öffne deine Home-Assistant-Instanz und dieses Repository im Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Öffne deine Home-Assistant-Instanz und richte PlayStation Plus ein.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)
[![Öffne deine Home-Assistant-Instanz und importiere den Blueprint für Benachrichtigungen.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml)

![Die Ansicht Neu des Dashboards: die Monatsspiele mit den verbleibenden Tagen und die neuen Spiele aus Spielekatalog und Klassiker-Katalog](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/dashboard.jpg)

> [!TIP]
> **Kostenlos und Open Source.** Wenn dir die Integration nützt, kannst du ihre Entwicklung unterstützen, auf GitHub oder ohne Konto auf Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Kein Konto, kein API-Schlüssel.** Die Integration liest, was Sony allen zeigt: den PlayStation Store, playstation.com und den PlayStation Blog.
- **Für dein Land und dein Abo.** Essential, Extra oder Premium: Sensoren, Kalender, Benachrichtigungen und Dashboard zeigen die Spiele deines Abos aus dem Store deines Landes.
- **Kein Monatsspiel mehr verpassen.** Der letzte Tag zum Sichern ist ein Sensor und ein Kalendereintrag, und ein paar Tage vorher kommt eine Erinnerung.
- **Merkliste.** Merke dir Spiele im Dashboard, oder trage einen beliebigen Titel in die To-do-Liste ein, auch einen, den PlayStation Plus noch nicht hat. Du erfährst, wenn er angekündigt wird, da ist oder entfernt wird.
- **Benachrichtigungen überallhin.** Ein Blueprint schickt Neuigkeiten an Handys (mit Cover und Store-Link), Notify-Entitäten, Fernseher, Alexa, Sprachausgabe, als dauerhafte Benachrichtigung oder an eigene Aktionen.
- **Dashboard inklusive.** Es steht gleich nach der Einrichtung in der Seitenleiste: Listen mit Covern, ein Detailfenster mit Screenshots und eine Suche mit Filtern für Katalog, Plattform, Genre, Altersfreigabe und Streaming.
- **Besser mit der Integration PlayStation Network.** Nutzt du sie, bekommt das Dashboard eine Ansicht mit deinen Trophäen, deinen Freunden und deiner Konsole.
- **In fünf Sprachen.** Deutsch, Englisch, Französisch, Spanisch und Italienisch. Korrekturen sind willkommen, als [Issue](https://github.com/DarthSonic/ha-playstation-plus/issues).

Braucht Home Assistant 2026.11 oder neuer.

**Auch auf Xbox oder PC unterwegs?** [Xbox Game Pass für Home Assistant](https://github.com/DarthSonic/ha-game-pass) macht dasselbe für die Spiele des Game Pass.

**Ist das PlayStation Network gestört?** [PSN Status für Home Assistant](https://github.com/DarthSonic/ha-psn-status) zeigt den Status aller PSN-Dienste und meldet Störungen.

**Ist das Xbox-Netzwerk gestört?** [Xbox Status für Home Assistant](https://github.com/DarthSonic/ha-xbox-status) zeigt den Status aller Xbox-Dienste und meldet Störungen.

## Installation

**Marketplace:** Nimm den ersten Knopf oben, oder öffne *Einstellungen → Marketplace* und füge
`https://github.com/DarthSonic/ha-playstation-plus` als benutzerdefiniertes Repository vom Typ *Integration* hinzu. Der Marketplace
verlangt zuerst ein verbundenes GitHub-Konto. Dann *PlayStation Plus* installieren und Home
Assistant neu starten.

**Von Hand:** Kopiere `custom_components/playstation_plus` in den Ordner `custom_components` deiner
Konfiguration und starte Home Assistant neu.

## Einrichtung

*Einstellungen → Geräte & Dienste → Integration hinzufügen → PlayStation Plus*, oder der zweite Knopf oben.

| Feld | Was es bewirkt |
| --- | --- |
| Store (Sprache und Land) | Zum Beispiel `de-DE` oder `de-AT`. Titel, Preise und die angebotenen Spiele hängen davon ab. |
| Dein Abo | Essential zeigt die Monatsspiele, Extra dazu den Spielekatalog, Premium auch den Klassiker-Katalog. Sony verrät der Integration nicht, welches Abo du hast, deshalb wählst du es selbst. |

*Konfigurieren* auf der Seite der Integration ändert das Abo und diese Werte:

| Option | Vorgabe | Was sie bewirkt |
| --- | --- | --- |
| Neue Spiele der letzten Wochen | 5 | So lange gilt ein Spiel als neu oder als entfernt. |
| Prüfen alle | 6 h | Stunden zwischen zwei Prüfungen. |
| Dashboard in der Seitenleiste | an | Zeigt das fertige Dashboard. |

## Entitäten

| Entität | Zeigt |
| --- | --- |
| *Monatsspiele* | Die Monatsspiele, die du jetzt sichern kannst |
| *Frist zum Sichern* | Den letzten Tag dafür; `estimated` ist wahr, wenn Sony ihn nicht genannt hat |
| *Neue Spiele* ¹ | Spiele, die in den letzten Wochen in den Spielekatalog oder den Klassiker-Katalog kamen |
| *Kommt demnächst* | Angekündigte Spiele, die noch nicht da sind |
| *Nächster Zugang* | Den Tag der nächsten angekündigten Spiele |
| *Entfernte Spiele* ¹ | Spiele, die in den letzten Wochen aus den Katalogen verschwunden sind |
| *Kataloggröße* ¹ | Spiele in den Katalogen deines Abos |
| *Gemerkte Spiele* | Die Spiele deiner Merkliste und wie es um sie steht |
| *Merkliste (To-do-Liste)* | Titel eintragen, abhaken oder entfernen |
| *Termine (Kalender)* | Zugänge und Fristen als ganztägige Termine |
| *Neuigkeiten (Ereignis)* | Meldet `monthly`, `added`, `announced`, `removed`, `deadline` oder `watchlist` |
| *Erinnerung zum Sichern: Tage vorher (Zahl)* | Wann die Erinnerung kommt; 0 schickt keine |

¹ Nur mit Extra oder Premium. Die Listen stehen im Attribut `games`, jedes Spiel mit `title`, `image`, `url`,
`date`, `until`, `genres`, `platforms`, `rating` und mehr. In die Recorder-Datenbank kommen sie nicht.

Die erste Prüfung nach der Einrichtung lernt nur die Listen; Neuigkeiten gibt es ab der zweiten.

## Gut zu wissen

- **Sony nennt keine Abgänge.** Katalogspiele verschwinden ohne eine Ankündigung, die die Integration lesen könnte. Ein „Bald weg“ gibt es für sie deshalb nicht. Sie stehen unter *Entfernte Spiele*, sobald sie bei zwei Prüfungen nacheinander im Store fehlen.
- **Termine können je Land abweichen.** Ankündigungen kommen aus dem PlayStation Blog, der seine Termine seit Juni 2026 für die USA, Großbritannien und Japan nennt. Ob ein Spiel da ist, liest die Integration immer aus dem Store deines Landes.
- **Geschätzte Fristen.** Nennt der Blog den letzten Tag der Monatsspiele nicht, nimmt die Integration den Tag vor dem ersten Dienstag des Folgemonats und kennzeichnet ihn als geschätzt.
- **Streaming braucht Premium** und wird nicht in jedem Land angeboten.
- **Die Schnittstellen sind nicht dokumentiert.** Sony kann sie jederzeit ändern. Dann behalten die Entitäten ihren letzten Stand, und das Protokoll nennt den Fehler, bis ein Update der Integration kommt.

## Benachrichtigungen

Importiere den Blueprint mit dem dritten Knopf oben oder unter *Einstellungen → Automationen & Szenen →
Blueprints* mit dieser Adresse:

```
https://github.com/DarthSonic/ha-playstation-plus/blob/main/blueprints/automation/playstation_plus/playstation_plus_news.yaml
```

Lege daraus eine Automation an, wähle die Arten von Neuigkeiten und beliebige Ziele, und stelle die Sprache
der Meldungen ein. *Ausführen* im Automations-Editor schickt eine Testmeldung.

Ohne den Blueprint löst du selbst auf die Ereignis-Entität aus. Ihre ID richtet sich nach der Sprache, die Home
Assistant beim Einrichten hatte, auf Deutsch also `event.playstation_plus_neuigkeiten`:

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

*PlayStation Plus* erscheint in der Seitenleiste, sobald die Integration eingerichtet ist. Ein Klick auf ein Spiel
öffnet seine Details mit Screenshots, Beschreibung, Bewertung und dem Knopf *Merken*.

Steht dort stattdessen *Timeout waiting for strategy element*, war die Seite beim Einrichten schon offen, oder sie
wurde geladen, während Home Assistant noch startete. Lade sie einmal neu; die App schließt und öffnest du neu.

![Die Details eines Spiels: Screenshots, der Knopf zum Merken, Bewertung, Abo, Katalog, Plattform, Herausgeber, Altersfreigabe, Preis und Beschreibung](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/details.jpg)

![Auf dem Handy: die Liste der Monatsspiele und neuen Spiele und die Details eines Spiels über den ganzen Bildschirm](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/phone.jpg)

- **Neu:** die Monatsspiele und was in die Kataloge kam.
- **Kommt & geht:** angekündigte Spiele, deine Merkliste und entfernte Spiele.
- **Meine PlayStation:** nur mit der [Integration PlayStation Network](https://www.home-assistant.io/integrations/playstation_network/) von Home Assistant: Trophäen, was du und deine Freunde spielen, und deine Konsole. [Richte sie ein](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_network), dann erscheint die Ansicht nach einem Neuladen der Seite.
- **Suche:** alle Spiele deines Abos mit Text und Filtern.

![Die Ansicht Suche: Suchfeld, Sortierung, Filter mit der Zahl der Spiele, die jeder zeigen würde, und die Spiele mit dem nötigen Abo](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/search.jpg)

Die Fußzeile enthält zwei kleine Links zur Unterstützung des Projekts. Das *x* darin blendet sie für 30 Tage
aus.

Dieses Dashboard lässt sich nicht bearbeiten. Für ein eigenes schalte in den Optionen *Dashboard in der
Seitenleiste* aus und wähle dann *Einstellungen → Dashboards → Dashboard hinzufügen → PlayStation Plus* (unter
*Community-Dashboards*). Das passt du in seiner Rohkonfiguration an. `layout: grid` zeigt Cover statt Listen;
`my_playstation`, `search` und `sponsor` auf `false` lassen eine Ansicht oder die Fußzeile weg:

```yaml
strategy:
  type: custom:playstation-plus
  layout: grid
  my_playstation: false
```

Die Listen gibt es auch als eigene Karte für jedes Dashboard:

```yaml
type: custom:playstation-plus-games
entity: sensor.playstation_plus_new_games
catalog: game_catalog
layout: grid
limit: 6
```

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

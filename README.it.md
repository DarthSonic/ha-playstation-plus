# PlayStation Plus per Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · **Italiano**

Shows the PlayStation Plus monthly games and the new, announced and removed games of the Game Catalog in Home Assistant.

<!-- ha-marketplace:exclude-start -->
[![Apri la tua istanza di Home Assistant e questo repository nel Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Apri la tua istanza di Home Assistant e configura PlayStation Plus.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)

> [!TIP]
> **Gratuita e open source.** Se l'integrazione ti è utile, puoi sostenerne lo sviluppo, su GitHub o, senza account, su Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Cosa fa.** Una riga per funzione, iniziando da ciò che porta all'utente.

Richiede Home Assistant 2026.11 o successivo.

## Installazione

**Marketplace:** usa il primo pulsante qui sopra, oppure apri *Impostazioni → Marketplace* e
aggiungi `https://github.com/DarthSonic/ha-playstation-plus` come repository personalizzato di tipo *Integrazione*. Il Marketplace
chiede prima di collegare un account GitHub. Poi installa *PlayStation Plus* e riavvia Home
Assistant.

**A mano:** copia `custom_components/playstation_plus` nella cartella `custom_components` della tua
configurazione e riavvia Home Assistant.

## Configurazione

Usa il secondo pulsante qui sopra, oppure apri *Impostazioni → Dispositivi e servizi → Aggiungi
integrazione* e scegli *PlayStation Plus*. Le opzioni della voce stabiliscono ogni quanto si aggiorna.

## Entità

| Entità | Mostra |
| --- | --- |
| *Numero* | Il numero di elementi, con gli elementi come attributo per le schede della dashboard |

## Assistenza

Hai trovato un errore o hai un'idea? [Apri una issue](https://github.com/DarthSonic/ha-playstation-plus/issues) e, per un errore,
allega la diagnostica (*Impostazioni → Dispositivi e servizi → PlayStation Plus → ⋮ → Scarica
diagnostica*).

Se l'integrazione ti è utile, puoi sostenerne lo sviluppo tramite
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) o, senza account GitHub,
su [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Sviluppo

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Su Linux esegui `pytest`. `sideload.ps1` copia l'integrazione via SSH su un Home Assistant per una
prova prima di una release. Questo README esiste in più lingue; una modifica va in tutte, e
`tests/test_repo_consistency.py` fallisce finché a una manca una sezione, un link, un'immagine, una
tabella o un blocco di codice delle altre.

## Licenza

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->

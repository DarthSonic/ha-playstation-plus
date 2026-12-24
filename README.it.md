# PlayStation Plus per Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.de.md) · [Français](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.fr.md) · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · **Italiano**

Scopri quali giochi porta PlayStation Plus ogni mese, fino a quando puoi riscattare i giochi mensili e quando
arriva un gioco che aspetti. Una dashboard pronta all'uso li mostra con la copertina, e una ricerca
attraversa tutto il catalogo del tuo abbonamento.

<!-- ha-marketplace:exclude-start -->
[![Apri la tua istanza di Home Assistant e questo repository nel Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Apri la tua istanza di Home Assistant e configura PlayStation Plus.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)
[![Apri la tua istanza di Home Assistant e importa il blueprint per le notifiche.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml)

![La vista Novità della dashboard: i giochi mensili con i giorni rimasti e i nuovi giochi del catalogo giochi e del catalogo dei classici](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratuita e open source.** Se l'integrazione ti è utile, puoi sostenerne lo sviluppo, su GitHub o, senza account, su Ko-fi:
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Nessun account, nessuna chiave API.** L'integrazione legge ciò che Sony mostra a tutti: il PlayStation Store, playstation.com e il PlayStation Blog.
- **Per il tuo paese e il tuo abbonamento.** Essential, Extra o Premium: sensori, calendario, notifiche e dashboard mostrano i giochi del tuo abbonamento, dallo Store del tuo paese.
- **Non perdere più un gioco mensile.** L'ultimo giorno per riscattarli è un sensore e un evento del calendario, e qualche giorno prima arriva un promemoria.
- **Giochi seguiti.** Segui i giochi dalla dashboard, oppure scrivi un titolo qualsiasi nella lista di cose da fare, anche se PlayStation Plus non lo ha ancora. Saprai quando viene annunciato, arriva o viene rimosso.
- **Notifiche ovunque.** Un blueprint invia le novità a telefoni (con copertina e link allo Store), entità di notifica, TV, Alexa, sintesi vocale, una notifica persistente o alle tue azioni.
- **Dashboard inclusa.** È nella barra laterale subito dopo la configurazione: elenchi con copertine, una finestra dei dettagli con screenshot e una ricerca con filtri per catalogo, piattaforma, genere, classificazione e streaming.
- **Meglio con l'integrazione PlayStation Network.** Se la usi, la dashboard ottiene una vista con i tuoi trofei, i tuoi amici e la tua console.
- **In cinque lingue.** Italiano, inglese, tedesco, francese e spagnolo. Le correzioni sono benvenute in una [issue](https://github.com/DarthSonic/ha-playstation-plus/issues).

Richiede Home Assistant 2026.11 o successivo.

**Giochi anche su Xbox o PC?** [Xbox Game Pass per Home Assistant](https://github.com/DarthSonic/ha-game-pass) fa lo stesso per i giochi del Game Pass.

**La PlayStation Network non funziona?** [PSN Status per Home Assistant](https://github.com/DarthSonic/ha-psn-status) mostra lo stato di tutti i servizi PSN e segnala le interruzioni.

**La rete Xbox non funziona?** [Xbox Status per Home Assistant](https://github.com/DarthSonic/ha-xbox-status) mostra lo stato di tutti i servizi Xbox e segnala le interruzioni.

## Installazione

**Marketplace:** usa il primo pulsante qui sopra, oppure apri *Impostazioni → Marketplace* e
aggiungi `https://github.com/DarthSonic/ha-playstation-plus` come repository personalizzato di tipo *Integrazione*. Il Marketplace
chiede prima di collegare un account GitHub. Poi installa *PlayStation Plus* e riavvia Home
Assistant.

**A mano:** copia `custom_components/playstation_plus` nella cartella `custom_components` della tua
configurazione e riavvia Home Assistant.

## Configurazione

*Impostazioni → Dispositivi e servizi → Aggiungi integrazione → PlayStation Plus*, oppure il secondo pulsante qui sopra.

| Campo | Che cosa fa |
| --- | --- |
| Store (lingua e paese) | Per esempio `it-IT` o `it-CH`. Titoli, prezzi e giochi disponibili dipendono da questo. |
| Il tuo abbonamento | Essential mostra i giochi mensili, Extra aggiunge il catalogo giochi, Premium anche il catalogo dei classici. Sony non dice all'integrazione quale abbonamento hai, quindi lo scegli tu. |

*Configura* nella pagina dell'integrazione cambia l'abbonamento e questi valori:

| Opzione | Predefinito | Che cosa fa |
| --- | --- | --- |
| Nuovi giochi delle ultime settimane | 5 | Per quanto tempo un gioco conta come nuovo o come rimosso. |
| Controlla ogni | 6 h | Ore tra due controlli. |
| Dashboard nella barra laterale | attiva | Mostra la dashboard già pronta. |

## Entità

| Entità | Mostra |
| --- | --- |
| *Giochi mensili* | I giochi mensili che puoi riscattare ora |
| *Scadenza per il riscatto* | L'ultimo giorno per farlo; `estimated` è vero se Sony non lo ha indicato |
| *Nuovi giochi* ¹ | I giochi entrati nel catalogo giochi o in quello dei classici nelle ultime settimane |
| *In arrivo* | I giochi annunciati che non ci sono ancora |
| *Prossimo arrivo* | Il giorno dei prossimi giochi annunciati |
| *Giochi rimossi* ¹ | I giochi usciti dai cataloghi nelle ultime settimane |
| *Dimensione del catalogo* ¹ | I giochi nei cataloghi del tuo abbonamento |
| *Numero di giochi seguiti* | I giochi che segui e la loro situazione |
| *Giochi seguiti (lista di cose da fare)* | Aggiungi un titolo, spuntalo o rimuovilo |
| *Calendario* | Arrivi e scadenze come eventi di un giorno intero |
| *Novità (evento)* | Segnala `monthly`, `added`, `announced`, `removed`, `deadline` o `watchlist` |
| *Promemoria per il riscatto: giorni prima (numero)* | Quando arriva il promemoria; 0 non ne invia |

¹ Solo con Extra o Premium. Gli elenchi sono nell'attributo `games`, ogni gioco con `title`, `image`, `url`,
`date`, `until`, `genres`, `platforms`, `rating` e altro. Non finiscono nel database del recorder.

Il primo controllo dopo la configurazione impara solo gli elenchi; le novità arrivano dal secondo in poi.

## Buono a sapersi

- **Sony non annuncia le uscite.** I giochi del catalogo se ne vanno senza un avviso che l'integrazione possa leggere, quindi per loro non esiste un «in uscita». Compaiono in *Giochi rimossi* quando mancano dallo Store in due controlli di seguito.
- **Le date possono variare da paese a paese.** Gli annunci vengono dal PlayStation Blog, che da giugno 2026 indica le date per Stati Uniti, Regno Unito e Giappone. La presenza di un gioco viene sempre letta dallo Store del tuo paese.
- **Scadenze stimate.** Se il blog non indica l'ultimo giorno dei giochi mensili, l'integrazione prende il giorno prima del primo martedì del mese successivo e lo segna come stima.
- **Lo streaming richiede Premium** e non è offerto in tutti i paesi.
- **Le interfacce non sono documentate.** Sony può cambiarle in qualsiasi momento. Le entità mantengono allora l'ultimo contenuto e il registro indica l'errore, fino a un aggiornamento dell'integrazione.

## Notifiche

Importa il blueprint con il terzo pulsante qui sopra, oppure in *Impostazioni → Automazioni e scene → Blueprint*
con questo indirizzo:

```
https://github.com/DarthSonic/ha-playstation-plus/blob/main/blueprints/automation/playstation_plus/playstation_plus_news.yaml
```

Crea un'automazione da esso, scegli i tipi di novità e le destinazioni che vuoi, e la lingua dei messaggi.
*Esegui* nell'editor delle automazioni invia un messaggio di prova.

Senza il blueprint, usa tu stesso l'entità evento come attivatore. Il suo identificativo segue la lingua che Home
Assistant aveva durante la configurazione:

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

*PlayStation Plus* appare nella barra laterale appena configuri l'integrazione. Un clic su un gioco apre i dettagli
con screenshot, descrizione, valutazione e il pulsante *Segui*.

Se invece compare *Timeout waiting for strategy element*, la pagina era già aperta durante la configurazione, oppure
è stata caricata mentre Home Assistant si avviava. Ricaricala una volta; chiudi e riapri l'app.

![I dettagli di un gioco: screenshot, il pulsante per seguirlo, valutazione, abbonamento, catalogo, piattaforma, editore, classificazione, prezzo e descrizione](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/details.jpg)

![Su un telefono: l'elenco dei giochi mensili e nuovi, e i dettagli di un gioco a tutto schermo](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/phone.jpg)

- **Novità:** i giochi mensili e ciò che è entrato nei cataloghi.
- **Arrivi e partenze:** i giochi annunciati, quelli che segui e quelli rimossi.
- **La mia PlayStation:** solo con l'[integrazione PlayStation Network](https://www.home-assistant.io/integrations/playstation_network/) di Home Assistant: trofei, a cosa giocate tu e i tuoi amici, e la tua console. [Configurala](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_network) e la vista appare dopo aver ricaricato la pagina.
- **Cerca:** tutti i giochi del tuo abbonamento con testo e filtri.

![La vista Ricerca: un campo di ricerca, l'ordinamento, i filtri con il numero di giochi che ciascuno mostrerebbe, e i giochi con l'abbonamento necessario](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/search.jpg)

Il piè di pagina ha due piccoli link per sostenere il progetto. La sua *x* lo nasconde per 30 giorni.

Questa dashboard non si può modificare. Per averne una tua, disattiva *Dashboard nella barra laterale* nelle opzioni,
poi scegli *Impostazioni → Dashboard → Aggiungi dashboard → PlayStation Plus* (in *Dashboard della community*). Quella
si adatta nella sua configurazione grezza. `layout: grid` mostra copertine al posto degli elenchi;
`my_playstation`, `search` e `sponsor` su `false` tolgono una vista o il piè di pagina:

```yaml
strategy:
  type: custom:playstation-plus
  layout: grid
  my_playstation: false
```

Gli elenchi esistono anche come scheda per qualsiasi dashboard:

```yaml
type: custom:playstation-plus-games
entity: sensor.playstation_plus_new_games
catalog: game_catalog
layout: grid
limit: 6
```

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

/* Dashboard of the PlayStation Plus integration for Home Assistant.
 *
 * A dashboard strategy (custom:playstation-plus) that builds its views from the entities of the
 * integration, and three cards: the game lists with a details dialog, the search, and the
 * footer. No other card is needed, and nothing is loaded from other sites but Sony's pictures.
 *
 * Text from Sony (titles, descriptions, addresses) goes through esc() and safeUrl() before it
 * becomes HTML.
 */

const DOMAIN = "playstation_plus";
const CARD_TYPE = "playstation-plus-games";
const SEARCH_TYPE = "playstation-plus-search";
const SUPPORT_TYPE = "playstation-plus-support";
const SUPPORT_LINKS = {
  github: "https://github.com/sponsors/DarthSonic",
  kofi: "https://ko-fi.com/darthsonic",
};
const BLUEPRINT_IMPORT =
  "https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=" +
  "https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints" +
  "%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml";
// The list each sensor holds, by its translation key.
const KIND_BY_KEY = {
  monthly_games: "monthly", new_games: "new", coming_soon: "coming", removed_games: "removed",
  watchlist: "watchlist",
};
const PLAN_NAMES = { essential: "Essential", extra: "Extra", premium: "Premium" };
const MAX_PLAYERS = 4;

/* --- texts ------------------------------------------------------------------------ */

const TEXT = {
  en: {
    title: "PlayStation Plus",
    views: { new: "New", upcoming: "Coming & going", psn: "My PlayStation", search: "Search" },
    catalog: { monthly: "Monthly games", game_catalog: "Game Catalog", classics: "Classics Catalog" },
    newIn: "New: {catalog}",
    coming: "Coming soon",
    removed: "Removed",
    watchlist: "Watchlist",
    deadline: "Claim by",
    nextArrival: "Next",
    size: "Games in the catalogs",
    emptyList: {
      monthly: "No monthly games are known right now.",
      new: "No new games in the last {weeks} weeks.",
      newOne: "No new games in the last week.",
      coming: "Nothing is announced right now.",
      removed: "No game was removed in the last {weeks} weeks. Sony names no departures in advance.",
      watchlist:
        "You are not watching any game. Open a game and tap “Watch”, or add a title to the " +
        "to-do list, also one PlayStation Plus does not have yet.",
      search: "No game fits this search and these filters.",
    },
    unavailable: "The list of games is not available right now.",
    pager: { page: "Page {page} of {pages}", previous: "Previous page", next: "Next page" },
    daysLeft: "{n} days left",
    oneDayLeft: "1 day left",
    lastDay: "last day",
    until: "until",
    estimated: "estimated",
    since: "since",
    newBadge: "New",
    available: "Playable now",
    gone: "not on PlayStation Plus",
    done: "done",
    streaming: "Streaming",
    stars: "{n} of 5 stars",
    support: { github: "Sponsor me on GitHub", kofi: "Support me on Ko-fi" },
    watch: {
      add: "Watch",
      added: "Watching",
      failed: "The watchlist could not be changed.",
      full: "The watchlist is full.",
      note: "You get a message when it is announced, arrives or is removed.",
      missing:
        "Messages about watched games are sent by an automation made from the blueprint " +
        "“PlayStation Plus – news notification”. There is none yet.",
      setup: "Import the blueprint and create one",
    },
    details: {
      monthly: "Monthly game: claim it by {date}",
      monthlyOpen: "Monthly game",
      since: "On PlayStation Plus since {date}",
      there: "On PlayStation Plus",
      comes: "Comes to PlayStation Plus on {date}",
      comesOpen: "Comes to PlayStation Plus",
      removed: "Removed; first missing on {date}",
      gone: "Not on PlayStation Plus",
      estimatedNote: "Sony has not named the last day. This one follows the usual rhythm.",
      plan: "Needs", catalog: "Catalog", publisher: "Publisher", released: "Released",
      platforms: "Playable on", players: "Players", age: "Age rating", price: "Price in the store",
      rating: "Rating", ratings: "{n} ratings", ratingsOne: "1 rating",
      streaming: "Streaming", streamingWith: "with Premium",
      store: "Open in the store", close: "Close", previous: "Previous", next: "Next",
      more: "Show more", less: "Show less", loading: "Loading details …",
      failed: "More details could not be loaded right now.", screenshot: "Screenshot {n} of {total}",
    },
    form: {
      entity: "Game list (sensor)", anchor: "Any PlayStation Plus sensor", layout: "Layout",
      list: "List", grid: "Covers", limit: "Most games", page_size: "Games per page",
      catalog: "Only this catalog", title: "Title",
    },
    setup:
      "The PlayStation Plus integration has no entities yet. " +
      "[Set it up](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus), " +
      "then reload this page.",
    playtime: "Console (last 7 days)",
    trophies: "Trophy level (30 days)",
    search: {
      label: "Search the catalogs", placeholder: "Title or publisher", clear: "Clear the search",
      filters: "Filters", reset: "Reset filters", remove: "Remove the filter {value}", sort: "Sort by",
      sorts: { added: "Latest additions", title: "Title", released: "Release date" },
      groups: {
        catalog: "Catalog", status: "Status", platform: "Platform", genre: "Genre", age: "Age rating",
        flags: "Features",
      },
      narrow: "Narrow the list", showAll: "Show all {n}", showFewer: "Show fewer",
      showResults: "Show results ({n})", results: "{n} games", resultsOne: "1 game",
      failed: "The search is not available right now.",
    },
  },
  de: {
    title: "PlayStation Plus",
    views: { new: "Neu", upcoming: "Kommt & geht", psn: "Meine PlayStation", search: "Suche" },
    catalog: { monthly: "Monatsspiele", game_catalog: "Spielekatalog", classics: "Klassiker-Katalog" },
    newIn: "Neu: {catalog}",
    coming: "Kommt demnächst",
    removed: "Entfernt",
    watchlist: "Merkliste",
    deadline: "Sichern bis",
    nextArrival: "Nächster Zugang",
    size: "Spiele in den Katalogen",
    emptyList: {
      monthly: "Zurzeit sind keine Monatsspiele bekannt.",
      new: "Keine neuen Spiele in den letzten {weeks} Wochen.",
      newOne: "Keine neuen Spiele in der letzten Woche.",
      coming: "Zurzeit ist nichts angekündigt.",
      removed:
        "In den letzten {weeks} Wochen wurde kein Spiel entfernt. Sony nennt Abgänge nicht vorab.",
      watchlist:
        "Du hast dir noch kein Spiel gemerkt. Öffne ein Spiel und tippe auf „Merken“, oder trage " +
        "einen Titel in die To-do-Liste ein, auch einen, den PlayStation Plus noch nicht hat.",
      search: "Kein Spiel passt zu dieser Suche und diesen Filtern.",
    },
    unavailable: "Die Spieleliste ist gerade nicht verfügbar.",
    pager: { page: "Seite {page} von {pages}", previous: "Vorherige Seite", next: "Nächste Seite" },
    daysLeft: "noch {n} Tage",
    oneDayLeft: "noch 1 Tag",
    lastDay: "letzter Tag",
    until: "bis",
    estimated: "geschätzt",
    since: "seit",
    newBadge: "Neu",
    available: "Jetzt spielbar",
    gone: "nicht bei PlayStation Plus",
    done: "erledigt",
    streaming: "Streaming",
    stars: "{n} von 5 Sternen",
    support: { github: "Unterstütze mich auf GitHub", kofi: "Unterstütze mich auf Ko-fi" },
    watch: {
      add: "Merken",
      added: "Gemerkt",
      failed: "Die Merkliste ließ sich nicht ändern.",
      full: "Die Merkliste ist voll.",
      note: "Du bekommst eine Nachricht, wenn es angekündigt wird, da ist oder entfernt wird.",
      missing:
        "Nachrichten zu gemerkten Spielen verschickt eine Automation aus dem Blueprint " +
        "„PlayStation Plus – news notification“. Bisher gibt es keine.",
      setup: "Blueprint importieren und eine anlegen",
    },
    details: {
      monthly: "Monatsspiel: bis {date} sichern",
      monthlyOpen: "Monatsspiel",
      since: "Seit {date} bei PlayStation Plus",
      there: "Bei PlayStation Plus",
      comes: "Kommt am {date} zu PlayStation Plus",
      comesOpen: "Kommt zu PlayStation Plus",
      removed: "Entfernt, fehlt seit {date}",
      gone: "Nicht bei PlayStation Plus",
      estimatedNote: "Sony hat den letzten Tag nicht genannt. Dieser folgt dem üblichen Rhythmus.",
      plan: "Benötigt", catalog: "Katalog", publisher: "Herausgeber", released: "Erschienen",
      platforms: "Spielbar auf", players: "Spieler", age: "Altersfreigabe", price: "Preis im Store",
      rating: "Bewertung", ratings: "{n} Bewertungen", ratingsOne: "1 Bewertung",
      streaming: "Streaming", streamingWith: "mit Premium",
      store: "Im Store öffnen", close: "Schließen", previous: "Zurück", next: "Weiter",
      more: "Mehr anzeigen", less: "Weniger anzeigen", loading: "Details werden geladen …",
      failed: "Weitere Details ließen sich gerade nicht laden.", screenshot: "Screenshot {n} von {total}",
    },
    form: {
      entity: "Spieleliste (Sensor)", anchor: "Ein beliebiger Sensor von PlayStation Plus",
      layout: "Darstellung", list: "Liste", grid: "Cover", limit: "Höchstens so viele Spiele",
      page_size: "Spiele je Seite", catalog: "Nur dieser Katalog", title: "Titel",
    },
    setup:
      "Die Integration PlayStation Plus hat noch keine Entitäten. " +
      "[Richte sie ein](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus) " +
      "und lade diese Seite neu.",
    playtime: "Konsole (letzte 7 Tage)",
    trophies: "Trophäen-Level (30 Tage)",
    search: {
      label: "Kataloge durchsuchen", placeholder: "Titel oder Herausgeber", clear: "Suche leeren",
      filters: "Filter", reset: "Filter zurücksetzen", remove: "Filter {value} entfernen",
      sort: "Sortieren nach",
      sorts: { added: "Zuletzt hinzugefügt", title: "Titel", released: "Erscheinungsdatum" },
      groups: {
        catalog: "Katalog", status: "Status", platform: "Plattform", genre: "Genre",
        age: "Altersfreigabe", flags: "Merkmale",
      },
      narrow: "Liste eingrenzen", showAll: "Alle {n} anzeigen", showFewer: "Weniger anzeigen",
      showResults: "Ergebnisse anzeigen ({n})", results: "{n} Spiele", resultsOne: "1 Spiel",
      failed: "Die Suche ist gerade nicht verfügbar.",
    },
  },
  fr: {
    title: "PlayStation Plus",
    views: { new: "Nouveautés", upcoming: "Arrivées et départs", psn: "Ma PlayStation", search: "Recherche" },
    catalog: {
      monthly: "Jeux mensuels", game_catalog: "Catalogue de jeux", classics: "Catalogue des classiques",
    },
    newIn: "Nouveau : {catalog}",
    coming: "Bientôt disponibles",
    removed: "Retirés",
    watchlist: "Liste de suivi",
    deadline: "À récupérer avant le",
    nextArrival: "Prochaine arrivée",
    size: "Jeux dans les catalogues",
    emptyList: {
      monthly: "Aucun jeu mensuel n’est connu pour le moment.",
      new: "Aucun nouveau jeu ces {weeks} dernières semaines.",
      newOne: "Aucun nouveau jeu la semaine dernière.",
      coming: "Rien n’est annoncé pour le moment.",
      removed:
        "Aucun jeu n’a été retiré ces {weeks} dernières semaines. Sony n’annonce pas les départs.",
      watchlist:
        "Vous ne suivez aucun jeu. Ouvrez un jeu et touchez « Suivre », ou ajoutez un titre à la " +
        "liste de tâches, même absent de PlayStation Plus.",
      search: "Aucun jeu ne correspond à cette recherche et à ces filtres.",
    },
    unavailable: "La liste des jeux n’est pas disponible pour le moment.",
    pager: { page: "Page {page} sur {pages}", previous: "Page précédente", next: "Page suivante" },
    daysLeft: "encore {n} jours",
    oneDayLeft: "encore 1 jour",
    lastDay: "dernier jour",
    until: "jusqu’au",
    estimated: "estimation",
    since: "depuis le",
    newBadge: "Nouveau",
    available: "Jouable maintenant",
    gone: "pas sur PlayStation Plus",
    done: "terminé",
    streaming: "Streaming",
    stars: "{n} étoiles sur 5",
    support: { github: "Soutenez-moi sur GitHub", kofi: "Soutenez-moi sur Ko-fi" },
    watch: {
      add: "Suivre",
      added: "Suivi",
      failed: "La liste de suivi n’a pas pu être modifiée.",
      full: "La liste de suivi est pleine.",
      note: "Vous recevez un message quand il est annoncé, arrive ou est retiré.",
      missing:
        "Les messages sur les jeux suivis sont envoyés par une automatisation créée avec le " +
        "blueprint « PlayStation Plus – news notification ». Il n’y en a pas encore.",
      setup: "Importer le blueprint et en créer une",
    },
    details: {
      monthly: "Jeu mensuel : à récupérer jusqu’au {date}",
      monthlyOpen: "Jeu mensuel",
      since: "Sur PlayStation Plus depuis le {date}",
      there: "Sur PlayStation Plus",
      comes: "Arrive sur PlayStation Plus le {date}",
      comesOpen: "Arrive sur PlayStation Plus",
      removed: "Retiré, absent depuis le {date}",
      gone: "Pas sur PlayStation Plus",
      estimatedNote: "Sony n’a pas indiqué le dernier jour. Celui-ci suit le rythme habituel.",
      plan: "Nécessite", catalog: "Catalogue", publisher: "Éditeur", released: "Sortie",
      platforms: "Jouable sur", players: "Joueurs", age: "Classification", price: "Prix dans le store",
      rating: "Note", ratings: "{n} notes", ratingsOne: "1 note",
      streaming: "Streaming", streamingWith: "avec Premium",
      store: "Ouvrir dans le store", close: "Fermer", previous: "Précédent", next: "Suivant",
      more: "Afficher plus", less: "Afficher moins", loading: "Chargement des détails …",
      failed: "Impossible de charger plus de détails pour le moment.",
      screenshot: "Capture {n} sur {total}",
    },
    form: {
      entity: "Liste de jeux (capteur)", anchor: "Un capteur PlayStation Plus", layout: "Présentation",
      list: "Liste", grid: "Jaquettes", limit: "Nombre maximal de jeux", page_size: "Jeux par page",
      catalog: "Seulement ce catalogue", title: "Titre",
    },
    setup:
      "L’intégration PlayStation Plus n’a pas encore d’entités. " +
      "[Configurez-la](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus), " +
      "puis rechargez cette page.",
    playtime: "Console (7 derniers jours)",
    trophies: "Niveau de trophées (30 jours)",
    search: {
      label: "Rechercher dans les catalogues", placeholder: "Titre ou éditeur",
      clear: "Effacer la recherche", filters: "Filtres", reset: "Réinitialiser les filtres",
      remove: "Retirer le filtre {value}", sort: "Trier par",
      sorts: { added: "Derniers ajouts", title: "Titre", released: "Date de sortie" },
      groups: {
        catalog: "Catalogue", status: "Statut", platform: "Plateforme", genre: "Genre",
        age: "Classification", flags: "Caractéristiques",
      },
      narrow: "Filtrer la liste", showAll: "Afficher les {n}", showFewer: "Afficher moins",
      showResults: "Afficher les résultats ({n})", results: "{n} jeux", resultsOne: "1 jeu",
      failed: "La recherche n’est pas disponible pour le moment.",
    },
  },
  es: {
    title: "PlayStation Plus",
    views: { new: "Novedades", upcoming: "Llegan y se van", psn: "Mi PlayStation", search: "Buscar" },
    catalog: {
      monthly: "Juegos mensuales", game_catalog: "Catálogo de juegos", classics: "Catálogo de clásicos",
    },
    newIn: "Nuevo: {catalog}",
    coming: "Próximamente",
    removed: "Retirados",
    watchlist: "Lista de seguimiento",
    deadline: "Conseguir hasta el",
    nextArrival: "Próxima llegada",
    size: "Juegos en los catálogos",
    emptyList: {
      monthly: "Ahora mismo no se conocen juegos mensuales.",
      new: "Sin juegos nuevos en las últimas {weeks} semanas.",
      newOne: "Sin juegos nuevos en la última semana.",
      coming: "Ahora mismo no hay nada anunciado.",
      removed:
        "No se ha retirado ningún juego en las últimas {weeks} semanas. Sony no avisa de las salidas.",
      watchlist:
        "No sigues ningún juego. Abre un juego y toca «Seguir», o añade un título a la lista de " +
        "tareas, aunque PlayStation Plus aún no lo tenga.",
      search: "Ningún juego coincide con esta búsqueda y estos filtros.",
    },
    unavailable: "La lista de juegos no está disponible ahora mismo.",
    pager: { page: "Página {page} de {pages}", previous: "Página anterior", next: "Página siguiente" },
    daysLeft: "quedan {n} días",
    oneDayLeft: "queda 1 día",
    lastDay: "último día",
    until: "hasta el",
    estimated: "estimación",
    since: "desde el",
    newBadge: "Nuevo",
    available: "Se puede jugar ya",
    gone: "no está en PlayStation Plus",
    done: "hecho",
    streaming: "Streaming",
    stars: "{n} de 5 estrellas",
    support: { github: "Patrocíname en GitHub", kofi: "Apóyame en Ko-fi" },
    watch: {
      add: "Seguir",
      added: "Siguiendo",
      failed: "No se ha podido cambiar la lista de seguimiento.",
      full: "La lista de seguimiento está llena.",
      note: "Recibes un mensaje cuando se anuncia, llega o se retira.",
      missing:
        "Los mensajes sobre los juegos que sigues los envía una automatización creada con el " +
        "blueprint «PlayStation Plus – news notification». Todavía no hay ninguna.",
      setup: "Importar el blueprint y crear una",
    },
    details: {
      monthly: "Juego mensual: consíguelo hasta el {date}",
      monthlyOpen: "Juego mensual",
      since: "En PlayStation Plus desde el {date}",
      there: "En PlayStation Plus",
      comes: "Llega a PlayStation Plus el {date}",
      comesOpen: "Llega a PlayStation Plus",
      removed: "Retirado, falta desde el {date}",
      gone: "No está en PlayStation Plus",
      estimatedNote: "Sony no ha indicado el último día. Este sigue el ritmo habitual.",
      plan: "Necesita", catalog: "Catálogo", publisher: "Editor", released: "Lanzamiento",
      platforms: "Disponible en", players: "Jugadores", age: "Clasificación", price: "Precio en la Store",
      rating: "Valoración", ratings: "{n} valoraciones", ratingsOne: "1 valoración",
      streaming: "Streaming", streamingWith: "con Premium",
      store: "Abrir en la Store", close: "Cerrar", previous: "Anterior", next: "Siguiente",
      more: "Mostrar más", less: "Mostrar menos", loading: "Cargando detalles …",
      failed: "Ahora mismo no se han podido cargar más detalles.", screenshot: "Captura {n} de {total}",
    },
    form: {
      entity: "Lista de juegos (sensor)", anchor: "Un sensor de PlayStation Plus", layout: "Diseño",
      list: "Lista", grid: "Portadas", limit: "Máximo de juegos", page_size: "Juegos por página",
      catalog: "Solo este catálogo", title: "Título",
    },
    setup:
      "La integración PlayStation Plus aún no tiene entidades. " +
      "[Configúrala](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus) " +
      "y después vuelve a cargar esta página.",
    playtime: "Consola (últimos 7 días)",
    trophies: "Nivel de trofeos (30 días)",
    search: {
      label: "Buscar en los catálogos", placeholder: "Título o editor", clear: "Borrar la búsqueda",
      filters: "Filtros", reset: "Restablecer los filtros", remove: "Quitar el filtro {value}",
      sort: "Ordenar por",
      sorts: { added: "Últimos añadidos", title: "Título", released: "Fecha de lanzamiento" },
      groups: {
        catalog: "Catálogo", status: "Estado", platform: "Plataforma", genre: "Género",
        age: "Clasificación", flags: "Características",
      },
      narrow: "Filtrar la lista", showAll: "Mostrar los {n}", showFewer: "Mostrar menos",
      showResults: "Ver resultados ({n})", results: "{n} juegos", resultsOne: "1 juego",
      failed: "La búsqueda no está disponible ahora mismo.",
    },
  },
  it: {
    title: "PlayStation Plus",
    views: { new: "Novità", upcoming: "Arrivi e partenze", psn: "La mia PlayStation", search: "Cerca" },
    catalog: {
      monthly: "Giochi mensili", game_catalog: "Catalogo giochi", classics: "Catalogo dei classici",
    },
    newIn: "Novità: {catalog}",
    coming: "In arrivo",
    removed: "Rimossi",
    watchlist: "Giochi seguiti",
    deadline: "Da riscattare entro il",
    nextArrival: "Prossimo arrivo",
    size: "Giochi nei cataloghi",
    emptyList: {
      monthly: "Al momento non si conoscono giochi mensili.",
      new: "Nessun nuovo gioco nelle ultime {weeks} settimane.",
      newOne: "Nessun nuovo gioco nell’ultima settimana.",
      coming: "Al momento non c’è nulla di annunciato.",
      removed:
        "Nessun gioco è stato rimosso nelle ultime {weeks} settimane. Sony non annuncia le uscite.",
      watchlist:
        "Non segui ancora nessun gioco. Apri un gioco e tocca «Segui», oppure aggiungi un titolo " +
        "alla lista di cose da fare, anche se PlayStation Plus non lo ha ancora.",
      search: "Nessun gioco corrisponde a questa ricerca e a questi filtri.",
    },
    unavailable: "L’elenco dei giochi al momento non è disponibile.",
    pager: { page: "Pagina {page} di {pages}", previous: "Pagina precedente", next: "Pagina successiva" },
    daysLeft: "ancora {n} giorni",
    oneDayLeft: "ancora 1 giorno",
    lastDay: "ultimo giorno",
    until: "fino al",
    estimated: "stima",
    since: "dal",
    newBadge: "Nuovo",
    available: "Giocabile ora",
    gone: "non su PlayStation Plus",
    done: "fatto",
    streaming: "Streaming",
    stars: "{n} stelle su 5",
    support: { github: "Sponsorizzami su GitHub", kofi: "Sostienimi su Ko-fi" },
    watch: {
      add: "Segui",
      added: "Seguito",
      failed: "Impossibile modificare i giochi seguiti.",
      full: "L’elenco dei giochi seguiti è pieno.",
      note: "Ricevi un messaggio quando viene annunciato, arriva o viene rimosso.",
      missing:
        "I messaggi sui giochi seguiti li invia un’automazione creata dal blueprint " +
        "«PlayStation Plus – news notification». Non ne esiste ancora nessuna.",
      setup: "Importa il blueprint e creane una",
    },
    details: {
      monthly: "Gioco mensile: da riscattare entro il {date}",
      monthlyOpen: "Gioco mensile",
      since: "Su PlayStation Plus dal {date}",
      there: "Su PlayStation Plus",
      comes: "Arriva su PlayStation Plus il {date}",
      comesOpen: "Arriva su PlayStation Plus",
      removed: "Rimosso, assente dal {date}",
      gone: "Non è su PlayStation Plus",
      estimatedNote: "Sony non ha indicato l’ultimo giorno. Questo segue il ritmo abituale.",
      plan: "Richiede", catalog: "Catalogo", publisher: "Editore", released: "Data di uscita",
      platforms: "Giocabile su", players: "Giocatori", age: "Classificazione", price: "Prezzo nello Store",
      rating: "Valutazione", ratings: "{n} valutazioni", ratingsOne: "1 valutazione",
      streaming: "Streaming", streamingWith: "con Premium",
      store: "Apri nello Store", close: "Chiudi", previous: "Precedente", next: "Successivo",
      more: "Mostra di più", less: "Mostra di meno", loading: "Caricamento dei dettagli …",
      failed: "Al momento non è stato possibile caricare altri dettagli.",
      screenshot: "Screenshot {n} di {total}",
    },
    form: {
      entity: "Elenco giochi (sensore)", anchor: "Un sensore di PlayStation Plus", layout: "Layout",
      list: "Elenco", grid: "Copertine", limit: "Numero massimo di giochi", page_size: "Giochi per pagina",
      catalog: "Solo questo catalogo", title: "Titolo",
    },
    setup:
      "L’integrazione PlayStation Plus non ha ancora entità. " +
      "[Configurala](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus), " +
      "poi ricarica questa pagina.",
    playtime: "Console (ultimi 7 giorni)",
    trophies: "Livello trofei (30 giorni)",
    search: {
      label: "Cerca nei cataloghi", placeholder: "Titolo o editore", clear: "Cancella la ricerca",
      filters: "Filtri", reset: "Azzera i filtri", remove: "Rimuovi il filtro {value}",
      sort: "Ordina per",
      sorts: { added: "Ultimi arrivi", title: "Titolo", released: "Data di uscita" },
      groups: {
        catalog: "Catalogo", status: "Stato", platform: "Piattaforma", genre: "Genere",
        age: "Classificazione", flags: "Caratteristiche",
      },
      narrow: "Filtra l’elenco", showAll: "Mostra tutti i {n}", showFewer: "Mostra meno",
      showResults: "Mostra risultati ({n})", results: "{n} giochi", resultsOne: "1 gioco",
      failed: "La ricerca al momento non è disponibile.",
    },
  },
};

function languageOf(hass) {
  return hass?.locale?.language || hass?.language || "en";
}

function texts(hass) {
  return TEXT[languageOf(hass).split("-")[0]] || TEXT.en;
}

function fill(text, values) {
  return text.replace(/\{(\w+)\}/g, (match, key) => (key in values ? values[key] : match));
}

/* --- finding the entities --------------------------------------------------------- */

function ownKey(hass, entityId) {
  // "domain.translation_key" of an entity of this integration, or null.
  const entity = hass?.entities?.[entityId];
  if (!entity || entity.platform !== DOMAIN || !entity.translation_key) return null;
  return `${entityId.split(".")[0]}.${entity.translation_key}`;
}

function ownEntities(hass) {
  // { "sensor.new_games": entity_id, … }; the integration has one entry at most.
  const found = {};
  for (const entityId of Object.keys(hass?.entities || {}).sort()) {
    const key = ownKey(hass, entityId);
    if (key) found[key] ??= entityId;
  }
  return Object.keys(found).length ? found : null;
}

function psnDevices(hass) {
  // Accounts and consoles of the PlayStation Network integration, the own account first.
  const devices = {};
  for (const [entityId, entity] of Object.entries(hass.entities || {})) {
    if (entity.platform !== "playstation_network" || !entity.device_id || entity.hidden) continue;
    const key = `${entityId.split(".")[0]}.${entity.translation_key || ""}`;
    devices[entity.device_id] ??= {};
    devices[entity.device_id][key] ??= entityId;
  }
  const players = [];
  const consoles = [];
  for (const [deviceId, entities] of Object.entries(devices)) {
    const device = hass.devices?.[deviceId];
    const name = device?.name_by_user || device?.name || "PlayStation";
    if (entities["media_player.playstation"]) consoles.push({ name, entities });
    else if (Object.keys(entities).some((key) => key.startsWith("sensor."))) {
      players.push({ name, entities });
    }
  }
  // Only the own account tells whether it has PlayStation Plus; the others are friends.
  const own = (player) => ("binary_sensor.ps_plus_status" in player.entities ? 0 : 1);
  players.sort((a, b) => own(a) - own(b) || a.name.localeCompare(b.name));
  return { players: players.slice(0, MAX_PLAYERS), consoles };
}

/* --- the strategy ----------------------------------------------------------------- */

function heading(text, icon, entity) {
  const badges = entity ? [{ type: "entity", entity, show_state: true, show_icon: false }] : [];
  return { type: "heading", heading: text, heading_style: "title", icon, badges };
}

function section(cards, columnSpan) {
  const result = { type: "grid", cards };
  if (columnSpan) result.column_span = columnSpan;
  return result;
}

function gamesCard(entity, kind, options, extra = {}) {
  const card = { type: `custom:${CARD_TYPE}`, entity, kind, ...extra };
  if (options.layout === "grid") card.layout = "grid";
  return card;
}

function badge(entity, name) {
  return { type: "entity", entity, name, show_name: true, show_state: true, show_icon: true };
}

function newView(own, T, options) {
  const sections = [];
  const monthly = own["sensor.monthly_games"];
  if (monthly) {
    sections.push(section([
      heading(T.catalog.monthly, "mdi:gift-outline", monthly),
      gamesCard(monthly, "monthly", options),
    ]));
  }
  const added = own["sensor.new_games"];
  if (added) {
    // The classics only with Premium; the sensor names the catalogs the plan has.
    const sizes = options.sizes || {};
    for (const [catalog, icon] of [
      ["game_catalog", "mdi:controller"], ["classics", "mdi:gamepad-square-outline"],
    ]) {
      if (catalog === "classics" && !(catalog in sizes)) continue;
      sections.push(section([
        heading(fill(T.newIn, { catalog: T.catalog[catalog] }), icon),
        gamesCard(added, "new", options, { catalog }),
      ]));
    }
  }
  const badges = [];
  if (own["sensor.claim_deadline"]) badges.push(badge(own["sensor.claim_deadline"], T.deadline));
  if (own["sensor.next_arrival"]) badges.push(badge(own["sensor.next_arrival"], T.nextArrival));
  if (own["sensor.catalog_size"]) badges.push(badge(own["sensor.catalog_size"], T.size));
  return {
    title: T.views.new, path: "new", icon: "mdi:new-box", type: "sections",
    max_columns: options.maxColumns, badges, sections,
  };
}

function upcomingView(own, T, options) {
  const sections = [];
  for (const [key, kind, title, icon] of [
    ["sensor.coming_soon", "coming", T.coming, "mdi:calendar-arrow-right"],
    ["sensor.watchlist", "watchlist", T.watchlist, "mdi:bookmark-outline"],
    ["sensor.removed_games", "removed", T.removed, "mdi:calendar-arrow-left"],
  ]) {
    if (own[key]) {
      sections.push(section([heading(title, icon, own[key]), gamesCard(own[key], kind, options)]));
    }
  }
  return {
    title: T.views.upcoming, path: "upcoming", icon: "mdi:calendar-clock", type: "sections",
    max_columns: Math.min(3, options.maxColumns), sections,
  };
}

function psnView(hass, T, options) {
  const { players, consoles } = psnDevices(hass);
  if (!players.length && !consoles.length) return null;
  const sections = [];
  for (const { name, entities: e } of players) {
    const cards = [heading(name, "mdi:account-circle", e["sensor.online_status"])];
    const playing = e["sensor.now_playing"];
    if (playing && e["image.now_playing_image"]) {
      cards.push({
        type: "conditional",
        conditions: [{ condition: "state", entity: playing, state_not: ["unknown", "unavailable"] }],
        card: {
          type: "picture-entity", entity: e["image.now_playing_image"], show_name: false,
          show_state: false,
        },
      });
    }
    for (const key of ["sensor.now_playing", "binary_sensor.ps_plus_status", "sensor.last_online"]) {
      if (e[key]) cards.push({ type: "tile", entity: e[key], name: { type: "entity" } });
    }
    for (const key of [
      "sensor.trophy_level", "sensor.trophy_level_progress", "sensor.earned_trophies_platinum",
      "sensor.earned_trophies_gold", "sensor.earned_trophies_silver",
      "sensor.earned_trophies_bronze",
    ]) {
      if (e[key]) {
        cards.push({
          type: "tile", entity: e[key], name: { type: "entity" }, grid_options: { columns: 6 },
        });
      }
    }
    if (e["binary_sensor.ps_plus_status"] && e["sensor.trophy_level"]) {
      cards.push({
        type: "statistics-graph", title: T.trophies, entities: [e["sensor.trophy_level"]],
        period: "day", days_to_show: 30, chart_type: "line", stat_types: ["max"], hide_legend: true,
      });
    }
    sections.push(section(cards));
  }
  for (const { name, entities: e } of consoles) {
    const player = e["media_player.playstation"];
    sections.push(section([
      heading(name, "mdi:sony-playstation"),
      { type: "media-control", entity: player },
      { type: "history-graph", title: T.playtime, entities: [player], hours_to_show: 168 },
    ]));
  }
  return {
    title: T.views.psn, path: "my-playstation", icon: "mdi:account-box-outline", type: "sections",
    max_columns: options.maxColumns, sections,
  };
}

function searchView(own, T, options) {
  // One card as wide as the view: the filters beside the games, or above them on a phone.
  const entity = own["sensor.monthly_games"];
  if (!entity) return null;
  const card = { type: `custom:${SEARCH_TYPE}`, entity, grid_options: { columns: "full" } };
  if (options.layout === "grid") card.layout = "grid";
  return {
    title: T.views.search, path: "search", icon: "mdi:magnify", type: "sections",
    max_columns: options.maxColumns, sections: [section([card], options.maxColumns)],
  };
}

class PlaystationPlusDashboardStrategy extends HTMLElement {
  static getCreateSuggestions(hass) {
    return { title: texts(hass).title, icon: "mdi:sony-playstation" };
  }

  static async generate(config, hass) {
    const T = texts(hass);
    const own = ownEntities(hass);
    const options = {
      maxColumns: Number(config.max_columns) || 4,
      layout: config.layout === "grid" ? "grid" : "list",
      sizes: hass.states?.[own?.["sensor.catalog_size"]]?.attributes,
    };
    let views;
    if (own) {
      views = [newView(own, T, options), upcomingView(own, T, options)];
      if (config.my_playstation !== false) views.push(psnView(hass, T, options));
      if (config.search !== false) views.push(searchView(own, T, options));
      views = views.filter(Boolean);
    } else {
      views = [{
        title: T.title, path: "playstation-plus", type: "sections",
        sections: [section([{ type: "markdown", content: T.setup }])],
      }];
    }
    if (config.sponsor !== false) {
      // The footer of a view: a section as wide as the view, below all others.
      for (const view of views) {
        view.sections.push(section(
          [{ type: `custom:${SUPPORT_TYPE}`, grid_options: { columns: "full" } }],
          view.max_columns || 4,
        ));
      }
    }
    return { title: config.title || T.title, views };
  }
}

/* --- games as HTML ---------------------------------------------------------------- */

const ESCAPES = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (c) => ESCAPES[c]);
}

function safeUrl(url) {
  return typeof url === "string" && url.startsWith("https://") ? url : "";
}

function sized(url, width) {
  // A picture of Sony's servers at the given width.
  const base = safeUrl(url).replace(/([?&])w=\d+&?/, "$1").replace(/[?&]$/, "");
  if (!base) return "";
  return `${base}${base.includes("?") ? "&" : "?"}w=${width}`;
}

function formatDate(value, hass) {
  // Dates come as days (2026-12-15), which are the same in every time zone.
  const date = new Date(value || NaN);
  if (Number.isNaN(date.getTime())) return "";
  const options = { day: "2-digit", month: "2-digit", year: "numeric", timeZone: "UTC" };
  try {
    return date.toLocaleDateString(languageOf(hass), options);
  } catch (err) {
    return date.toISOString().slice(0, 10);
  }
}

function formatNumber(value, hass, digits = 1) {
  try {
    return Number(value).toLocaleString(languageOf(hass), { maximumFractionDigits: digits });
  } catch (err) {
    return String(value);
  }
}

function daysText(game, T) {
  if (typeof game.days_left !== "number") return "";
  if (game.days_left <= 0) return T.lastDay;
  return game.days_left === 1 ? T.oneDayLeft : fill(T.daysLeft, { n: game.days_left });
}

function planTag(plan, shape = "tag") {
  return Object.hasOwn(PLAN_NAMES, plan)
    ? `<span class="${shape} plan ${plan}">${PLAN_NAMES[plan]}</span>`
    : "";
}

function ratingHtml(rating, hass, T) {
  // The average rating as five stars, filled to the rating, and as a number.
  const value = Math.max(0, Math.min(5, Number(rating) || 0));
  const number = formatNumber(value, hass);
  return (
    `<span class="rating" role="img" aria-label="${esc(fill(T.stars, { n: number }))}">` +
    `<span class="stars"><span class="on" style="width:${Math.round(value * 20)}%">★★★★★</span>` +
    `★★★★★</span> ${esc(number)}</span>`
  );
}

function modeOf(game, kind) {
  // How a game stands: by its list, or in the watchlist and the search by its own state.
  if (kind !== "watchlist" && kind !== "search") return kind;
  if (game.status === "gone") return "gone";
  if (game.status === "coming") return "coming";
  if (game.catalog === "monthly") return "monthly";
  return game.status === "new" ? "new" : "available";
}

function detailParts(game, kind, T, hass) {
  // The first line under a title, up to the genres; strings are HTML, already escaped.
  const parts = [];
  const date = (value) => esc(formatDate(value, hass));
  const mode = modeOf(game, kind);
  const mixed = kind === "watchlist" || kind === "search";
  if (game.watched && kind !== "watchlist") parts.push("🔖");
  if (game.completed) parts.push(`✓ ${esc(T.done)}`);
  if (mode === "monthly") {
    if (mixed) parts.push(`<b>${esc(T.details.monthlyOpen)}</b>`);
    const days = daysText(game, T);
    if (days) parts.push(game.days_left <= 7 ? `<b>⏳ ${esc(days)}</b>` : esc(days));
    if (game.until) {
      const note = game.until_estimated ? ` (${esc(T.estimated)})` : "";
      parts.push(`${esc(T.until)} ${date(game.until)}${note}`);
    }
  } else if (mode === "coming") {
    if (mixed) parts.push(`<b>${esc(T.coming)}</b>`);
    if (game.date) parts.push(`<b>${date(game.date)}</b>`);
  } else if (mode === "gone") {
    parts.push(esc(T.gone));
  } else {
    if (mixed && mode === "new") parts.push(`<b>${esc(T.newBadge)}</b>`);
    if (kind === "watchlist") parts.push(esc(T.catalog[game.catalog] || ""));
    if (game.date) parts.push(mode === "removed" ? `${esc(T.since)} ${date(game.date)}` : date(game.date));
  }
  const genres = (game.genres || []).slice(0, 2).join(", ");
  if (genres) parts.push(esc(genres));
  return parts.filter(Boolean);
}

function listHtml(games, kind, T, hass, { catalog = "" } = {}) {
  return games
    .map((game, index) => {
      const cover = safeUrl(game.image);
      const details = detailParts(game, kind, T, hass).join(" · ");
      const meta = [];
      if (game.rating) meta.push(ratingHtml(game.rating, hass, T));
      if (game.platforms?.length) {
        meta.push(`<span class="platform">${esc(game.platforms.join(", "))}</span>`);
      }
      // The plan where games of several plans stand together.
      const tag = kind === "monthly" || catalog || modeOf(game, kind) === "gone" ? "" : planTag(game.plan);
      const image = cover
        ? `<img class="cover" src="${esc(cover)}" alt="" loading="lazy" width="64" height="64">`
        : `<span class="cover none"><ha-icon icon="mdi:controller"></ha-icon></span>`;
      return (
        `<button class="game${game.completed ? " done" : ""}" type="button" data-index="${index}" ` +
        `aria-haspopup="dialog">${image}<span class="text">` +
        `<span class="title">${esc(game.title)}</span>` +
        (details ? `<span class="details">${details}</span>` : "") +
        // A narrow tile breaks the line after a separator, never before one.
        (meta.length ? `<span class="details meta">${meta.join("\u00a0· ")}</span>` : "") +
        (tag ? `<span class="details tags">${tag}</span>` : "") +
        `</span></button>`
      );
    })
    .join("");
}

function statusText(game, kind, T, hass) {
  const D = T.details;
  const mode = modeOf(game, kind);
  const date = formatDate(game.date, hass);
  if (mode === "monthly") {
    if (!game.until) return D.monthlyOpen;
    return `${fill(D.monthly, { date: formatDate(game.until, hass) })} (${daysText(game, T)})`;
  }
  if (mode === "coming") return date ? fill(D.comes, { date }) : D.comesOpen;
  if (mode === "removed") return date ? fill(D.removed, { date }) : D.gone;
  if (mode === "gone") return D.gone;
  return date ? fill(D.since, { date }) : D.there;
}

function slidesHtml(game, details, T) {
  const shots = (details?.screenshots || []).filter(safeUrl);
  const slides = shots.map((url, index) => {
    const srcset = [960, 1600, 2560].map((w) => `${esc(sized(url, w))} ${w}w`).join(", ");
    return (
      `<figure class="slide"><img src="${esc(sized(url, 1600))}" srcset="${srcset}" ` +
      `sizes="(max-width: 600px) 100vw, min(1500px, 80vw)" ` +
      `loading="${index === 0 ? "eager" : "lazy"}" ` +
      `alt="${esc(fill(T.details.screenshot, { n: index + 1, total: shots.length }))}"></figure>`
    );
  });
  if (!slides.length) {
    const hero = safeUrl(details?.hero) || sized(game.image, 600);
    if (hero) slides.push(`<figure class="slide"><img src="${esc(hero)}" alt=""></figure>`);
  }
  return slides;
}

function watchHtml(T, { watched = false, pending = false, error = "", listening = null } = {}) {
  // The watch button and, when nobody would send the messages, a hint. HTML, escaped.
  const W = T.watch;
  let note = "";
  if (watched && listening === true) note = `<span class="remind-label">${esc(W.note)}</span>`;
  let hint = "";
  if (watched && listening === false) {
    hint =
      `<p class="note hint">${esc(W.missing)} <a href="${esc(BLUEPRINT_IMPORT)}" target="_blank" ` +
      `rel="noreferrer noopener">${esc(W.setup)}</a></p>`;
  }
  return (
    `<div class="remind-row"><button class="toggle" type="button" data-action="watch" ` +
    `aria-pressed="${watched}"${pending ? " disabled" : ""}>` +
    `<ha-icon icon="${watched ? "mdi:bookmark" : "mdi:bookmark-outline"}"></ha-icon>` +
    `${esc(watched ? W.added : W.add)}</button>${note}</div>` +
    (error ? `<p class="note warn" role="alert">${esc(error)}</p>` : "") +
    hint
  );
}

function dialogHtml(game, details, state, { kind, T, hass, watch }) {
  const D = T.details;
  const slides = slidesHtml(game, details, T);
  const media = slides.length
    ? `<div class="media"><div class="slides">${slides.join("")}</div>` +
      (slides.length > 1
        ? `<button class="nav prev" type="button" data-action="prev" aria-label="${esc(D.previous)}" disabled>` +
          `<ha-icon icon="mdi:chevron-left"></ha-icon></button>` +
          `<button class="nav next" type="button" data-action="next" aria-label="${esc(D.next)}">` +
          `<ha-icon icon="mdi:chevron-right"></ha-icon></button>` +
          `<span class="counter">1 / ${slides.length}</span>`
        : "") +
      `</div>`
    : "";

  const chips = [`<span class="chip strong">${esc(statusText(game, kind, T, hass))}</span>`];
  const gone = ["gone", "removed"].includes(modeOf(game, kind));
  for (const genre of game.genres || []) chips.push(`<span class="chip">${esc(genre)}</span>`);

  const facts = [];
  const factHtml = (label, html) => {
    if (html) facts.push(`<dt>${esc(label)}</dt><dd>${html}</dd>`);
  };
  const fact = (label, value) => factHtml(label, value ? esc(value) : "");
  const known = { ...game, ...(details || {}) };
  if (known.rating) {
    const n = known.rating_count;
    const ratings = n === 1 ? D.ratingsOne : fill(D.ratings, { n: formatNumber(n, hass, 0) });
    factHtml(D.rating, `${ratingHtml(known.rating, hass, T)}${n ? ` (${esc(ratings)})` : ""}`);
  }
  if (!gone) {
    factHtml(D.plan, planTag(game.plan, "chip"));
    fact(D.catalog, T.catalog[game.catalog]);
  }
  if (game.platforms?.length) {
    const pills = game.platforms.map((name) => `<span class="chip">${esc(name)}</span>`).join("");
    factHtml(D.platforms, `<span class="pills">${pills}</span>`);
  }
  if (known.streaming && !gone) fact(D.streaming, D.streamingWith);
  fact(D.players, known.players);
  fact(D.publisher, known.publisher);
  fact(D.released, formatDate(known.release_date, hass));
  fact(D.age, known.age_rating);
  fact(D.price, known.price);

  let text = "";
  if (game.until_estimated && game.until) text += `<p class="note">${esc(D.estimatedNote)}</p>`;
  if (state === "loading") text += `<p class="note">${esc(D.loading)}</p>`;
  else if (details?.description) {
    const long = details.description.length > 700;
    text +=
      `<p class="description${long ? " clamped" : ""}">${esc(details.description)}</p>` +
      (long
        ? `<button class="button text more" type="button" data-action="more">${esc(D.more)}</button>`
        : "");
  }
  if (state === "error" || (state === "done" && details && !details.complete)) {
    text += `<p class="note">${esc(D.failed)}</p>`;
  }

  const url = safeUrl(details?.url) || safeUrl(game.url);
  return (
    `<div class="scroll">${media}<div class="body">` +
    `<h2 id="psp-title">${esc(game.title)}</h2>` +
    `<div class="chips">${chips.join("")}</div>` +
    `<div class="remind">${watchHtml(T, watch)}</div>` +
    (facts.length ? `<dl class="facts">${facts.join("")}</dl>` : "") +
    text +
    `</div></div><div class="actions">` +
    (url
      ? `<a class="button primary" href="${esc(url)}" target="_blank" rel="noreferrer noopener">` +
        `<ha-icon icon="mdi:open-in-new"></ha-icon>${esc(D.store)}</a>`
      : "") +
    `<button class="button text" type="button" data-action="close" autofocus>${esc(D.close)}</button>` +
    `</div>`
  );
}

const CARD_STYLE = `
  :host { display: block; }
  .games { padding: 8px; }
  .games.list { display: flex; flex-direction: column; gap: 2px; }
  .games.grid {
    display: grid; gap: 12px 10px;
    grid-template-columns: repeat(auto-fill, minmax(min(112px, 40%), 1fr));
  }
  button.game {
    all: unset; box-sizing: border-box; display: flex; align-items: center; gap: 12px;
    width: 100%; padding: 6px 8px; border-radius: 12px; cursor: pointer;
    color: var(--primary-text-color); -webkit-tap-highlight-color: transparent;
  }
  button.game:hover { background: var(--secondary-background-color); }
  button.game:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 1px; }
  .cover {
    flex: none; width: 64px; height: 64px; border-radius: 8px; object-fit: cover;
    background: var(--secondary-background-color);
  }
  .cover.none { display: flex; align-items: center; justify-content: center;
    color: var(--secondary-text-color); }
  .text { min-width: 0; display: flex; flex-direction: column; gap: 2px; }
  .title { font-weight: 500; line-height: 1.3; overflow-wrap: anywhere; }
  .details { color: var(--secondary-text-color); font-size: 0.875em; line-height: 1.35; }
  .details b { color: var(--primary-text-color); font-weight: 600; }
  .details.tags { display: flex; flex-wrap: wrap; align-items: center; gap: 3px 6px; }
  /* The plans; a theme can set its own colours. */
  .plan.essential { background: var(--psp-essential-color, #ffd23f); color: #1d1d1f; }
  .plan.extra { background: var(--psp-extra-color, #ff9f43); color: #1d1d1f; }
  .plan.premium { background: var(--psp-premium-color, #3f3d9e); color: #fff; }
  /* Quieter in the lists than in the details: there they repeat on every line. Darker,
     not more transparent: on a light card that would fade the white text. */
  .tag {
    display: inline-block; white-space: nowrap; padding: 0 7px; border-radius: 8px;
    font-size: 0.92em; line-height: 1.55; font-weight: 500;
    filter: brightness(var(--psp-tag-brightness, 0.8));
  }
  .rating, .platform { white-space: nowrap; }
  .stars {
    position: relative; display: inline-block; line-height: 1;
    color: var(--disabled-text-color, rgba(127, 127, 127, 0.45));
  }
  .stars .on {
    position: absolute; left: 0; top: 0; overflow: hidden; white-space: nowrap;
    color: var(--psp-star-color, #ffb900);
  }
  button.game.done .cover, button.game.done .title { opacity: 0.55; }
  .grid button.game { flex-direction: column; align-items: stretch; gap: 6px; padding: 4px; }
  .grid .cover { width: 100%; height: auto; aspect-ratio: 1; border-radius: 10px; }
  .grid .title, .grid .details:not(.tags, .meta) {
    display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden;
  }
  .grid .title { font-size: 0.92em; }
  .grid .details { font-size: 0.8em; }
  .grid .tag { white-space: normal; }
  .empty { margin: 8px; color: var(--secondary-text-color); }
  .games.grid > .empty { grid-column: 1 / -1; }
  /* Pages: the buttons at the top and the bottom right of the card. */
  .pager {
    display: flex; align-items: center; justify-content: flex-end; gap: 2px;
    padding: 4px 8px 0; color: var(--secondary-text-color); font-size: 0.875rem;
  }
  .pager.bottom { padding: 0 8px 4px; }
  .pager[hidden] { display: none; }
  .pager .page { margin-right: 6px; font-variant-numeric: tabular-nums; }
  .pager button {
    all: unset; box-sizing: border-box; display: inline-flex; align-items: center;
    justify-content: center; width: 40px; height: 40px; border-radius: 50%; cursor: pointer;
    color: var(--primary-text-color); -webkit-tap-highlight-color: transparent;
  }
  .pager button:hover { background: var(--secondary-background-color, rgba(127, 127, 127, 0.15)); }
  .pager button:focus-visible { outline: 2px solid var(--primary-color); }
  .pager button[disabled] { opacity: 0.35; cursor: default; background: none; }
  .games.loading { opacity: 0.5; transition: opacity 0.2s; }
  /* The bottom buttons bring the top of the card back into view, below the toolbar and the
     heading above the card. */
  ha-card { scroll-margin-top: calc(var(--header-height, 56px) + 64px); }
  /* In a card wide enough for two of them the list rows stand in columns, as many as fit, and
     wrap like text: no scrollbar of their own. A narrow card (a column of the view, a phone)
     keeps one column. */
  ha-card { container-type: inline-size; }
  @container (min-width: 640px) {
    /* 296 px: in a view 1920 px wide five columns, so a page of twenty is four rows. */
    .games.list {
      display: grid; gap: 2px 12px;
      grid-template-columns: repeat(auto-fill, minmax(296px, 1fr));
    }
    .games.list > .empty { grid-column: 1 / -1; }
  }

  dialog {
    box-sizing: border-box; width: min(1100px, calc(100vw - 48px));
    max-width: calc(100vw - 48px); max-height: calc(100dvh - 48px);
    padding: 0; border: none; overflow: hidden;
    border-radius: var(--ha-dialog-border-radius, 24px);
    background: var(--card-background-color, var(--ha-card-background, #fff));
    color: var(--primary-text-color);
    box-shadow: 0 12px 48px rgba(0, 0, 0, 0.45);
  }
  dialog[open] { display: flex; flex-direction: column; }
  dialog::backdrop { background: rgba(0, 0, 0, 0.62); }
  .scroll { flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain; }
  .media { position: relative; background: #000; }
  .slides {
    display: flex; overflow-x: auto; scroll-snap-type: x mandatory; scroll-behavior: smooth;
    scrollbar-width: none;
  }
  .slides::-webkit-scrollbar { display: none; }
  .slide {
    flex: 0 0 100%; margin: 0; scroll-snap-align: center; aspect-ratio: 16 / 9;
    max-height: 62dvh; display: flex; align-items: center; justify-content: center;
  }
  .slide img { width: 100%; height: 100%; object-fit: contain; display: block; }
  .nav {
    all: unset; position: absolute; top: 50%; transform: translateY(-50%);
    width: 44px; height: 44px; border-radius: 50%; cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    background: rgba(0, 0, 0, 0.55); color: #fff;
  }
  .nav:focus-visible { outline: 2px solid #fff; }
  .nav[disabled] { opacity: 0; pointer-events: none; }
  .nav.prev { left: 10px; }
  .nav.next { right: 10px; }
  .counter {
    position: absolute; right: 12px; bottom: 10px; padding: 2px 10px; border-radius: 12px;
    background: rgba(0, 0, 0, 0.55); color: #fff; font-size: 0.8em;
  }
  .body { padding: 20px 24px 8px; }
  h2 { margin: 0 0 10px; font-size: 1.5em; line-height: 1.25; font-weight: 500; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 14px; }
  .chip {
    padding: 4px 10px; border-radius: 16px; font-size: 0.85em;
    background: var(--secondary-background-color);
  }
  .chip.strong { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .chip.plan { font-weight: 500; }
  .pills { display: flex; flex-wrap: wrap; gap: 4px 6px; }
  .pills .chip { padding: 2px 9px; font-size: 0.92em; }
  .remind { margin: 0 0 14px; }
  .remind-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .remind-label { color: var(--secondary-text-color); font-size: 0.92em; margin-right: 2px; }
  button.toggle {
    all: unset; box-sizing: border-box; cursor: pointer; display: inline-flex;
    align-items: center; gap: 6px; min-height: 40px; padding: 6px 14px; border-radius: 20px;
    border: 1px solid var(--divider-color); color: var(--primary-text-color); font-size: 0.92em;
    -webkit-tap-highlight-color: transparent;
  }
  button.toggle:hover { background: var(--secondary-background-color); }
  button.toggle[aria-pressed="true"] {
    background: var(--primary-color); border-color: var(--primary-color);
    color: var(--text-primary-color, #fff);
  }
  button.toggle[disabled] { opacity: 0.6; cursor: progress; }
  button.toggle:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  button.toggle ha-icon { --mdc-icon-size: 18px; }
  .note.hint { font-style: normal; margin: 10px 0 0; line-height: 1.45; }
  .note.hint a { color: var(--primary-color); font-weight: 500; }
  .note.warn { font-style: normal; color: var(--error-color, #db4437); }
  .facts {
    display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 4px 16px;
    align-items: baseline; margin: 0 0 14px; font-size: 0.92em;
  }
  .facts dt { color: var(--secondary-text-color); }
  .facts dd { margin: 0; overflow-wrap: anywhere; }
  /* Every value starts at the same edge, the buttons with their box: a fine edge shows where
     the grey ones start, which their background alone hardly does on dark themes. */
  .facts .chip:not(.plan) { box-shadow: inset 0 0 0 1px var(--divider-color); }
  .description { white-space: pre-line; line-height: 1.5; margin: 0 0 6px; }
  .description.clamped {
    display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 8; overflow: hidden;
  }
  .note { color: var(--secondary-text-color); font-style: italic; margin: 6px 0; }
  .actions {
    flex: none; display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px;
    padding: 12px 24px 16px; border-top: 1px solid var(--divider-color);
  }
  .button {
    all: unset; box-sizing: border-box; cursor: pointer; display: inline-flex;
    align-items: center; gap: 8px; padding: 10px 18px; border-radius: 20px; font-weight: 500;
  }
  .button:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .button.text { color: var(--primary-color); }
  .button.more { padding: 6px 0; }
  .button ha-icon { --mdc-icon-size: 18px; }

  @media (max-width: 600px) {
    dialog {
      width: 100vw; max-width: 100vw; height: 100dvh; max-height: 100dvh; margin: 0;
      border-radius: 0;
    }
    .body { padding: 16px 16px 8px; }
    .actions { padding: 10px 16px calc(10px + env(safe-area-inset-bottom)); }
  }
  /* Landscape screens: pictures on the left, text on the right, so the text stays in view. */
  @media (orientation: landscape) and (min-width: 900px),
    (orientation: landscape) and (max-height: 540px) {
    .scroll { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); }
    .media { position: sticky; top: 0; align-self: start; }
  }
  /* Phones held sideways: the whole screen. */
  @media (orientation: landscape) and (max-height: 540px) {
    dialog {
      width: 100vw; max-width: 100vw; height: 100dvh; max-height: 100dvh; margin: 0;
      border-radius: 0;
    }
    .slide { max-height: calc(100dvh - 70px); }
    .actions { padding: 8px 16px calc(8px + env(safe-area-inset-bottom)); }
  }
  /* Large screens and TVs: larger, so it reads from a distance. */
  @media (min-width: 1800px) {
    dialog { width: min(1500px, 80vw); max-width: 80vw; font-size: 1.12em; }
  }
  @media (min-width: 2400px) {
    dialog { width: min(2400px, 72vw); max-width: 72vw; font-size: 1.5em; }
    .nav { width: 60px; height: 60px; }
  }
`;

/* --- game list card --------------------------------------------------------------- */

// Details already fetched in this browser tab, by game id.
const detailsCache = new Map();
const DETAILS_CACHE_SIZE = 60;

function catalogOptions(T) {
  return Object.entries(T.catalog).map(([value, label]) => ({ value, label }));
}

class PlaystationPlusGamesCard extends HTMLElement {
  constructor() {
    super();
    this._config = undefined;
    this._hass = undefined;
    this._stateObj = undefined;
    this._games = [];
    this._page = 0;
    this._current = null;
    this._slide = 0;
    this._target = null;
    this._frame = 0;
    this._focusPager = null;
    this._resetWatch();
  }

  _resetWatch() {
    this._watch = { listening: null, pending: false, error: "", override: null };
  }

  connectedCallback() {
    if (this.shadowRoot) return;
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = this._template();
    this._list = this.shadowRoot.querySelector(".games");
    this._card = this.shadowRoot.querySelector("ha-card");
    this._pagers = [...this.shadowRoot.querySelectorAll(".pager")];
    this._dialog = this.shadowRoot.querySelector("dialog");
    this._list.addEventListener("click", (ev) => {
      const button = ev.target.closest("button.game");
      if (button) this._open(Number(button.dataset.index));
    });
    for (const pager of this._pagers) {
      pager.addEventListener("click", (ev) => {
        const button = ev.target.closest("button[data-step]");
        if (button && !button.disabled) {
          this._turn(Number(button.dataset.step), pager.classList.contains("bottom"));
        }
      });
    }
    this._dialog.addEventListener("click", (ev) => this._onDialogClick(ev));
    this._dialog.addEventListener("keydown", (ev) => this._onDialogKey(ev));
    this._dialog.addEventListener("close", () => {
      this._dialog.innerHTML = "";
      this._current = null;
    });
    this._wire();
    this._render();
  }

  _template() {
    return (
      `<style>${CARD_STYLE}</style><ha-card><div class="pager top" hidden></div>` +
      `<div class="games"></div><div class="pager bottom" hidden></div></ha-card>` +
      `<dialog aria-labelledby="psp-title"></dialog>`
    );
  }

  _wire() {
    // More parts of a card built on this one.
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("entity is required");
    this._config = { layout: "list", ...config };
    this._stateObj = undefined;
    this._page = 0;
    this._render();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    const stateObj = hass.states[this._config?.entity];
    const sameLanguage = previous && languageOf(previous) === languageOf(hass);
    if (sameLanguage && stateObj === this._stateObj) return;
    this._render();
    this._renderWatch();
  }

  get hass() {
    return this._hass;
  }

  getCardSize() {
    return Math.max(2, Math.min(10, this._games.length + 1));
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _kind() {
    if (this._config.kind && TEXT.en.emptyList[this._config.kind]) return this._config.kind;
    return KIND_BY_KEY[ownKey(this._hass, this._config.entity)?.split(".")[1]] || "new";
  }

  /* --- pages --- */

  _turn(step, fromBottom) {
    this._page = Math.max(0, this._page + step);
    this._focusPager = { bottom: fromBottom, step };
    this._render();
    this._toTop(fromBottom);
  }

  _toTop(fromBottom) {
    // From the bottom buttons the new page starts above: back to the top of the card.
    if (fromBottom && this._card.getBoundingClientRect().top < 0) {
      this._card.scrollIntoView({ block: "start", behavior: "smooth" });
    }
  }

  _renderPager(page, pages, T) {
    const P = T.pager;
    for (const pager of this._pagers) {
      const bottom = pager.classList.contains("bottom");
      const html = pages < 2
        ? ""
        : `<span class="page"${bottom ? "" : ' aria-live="polite"'}>` +
          `${esc(fill(P.page, { page: page + 1, pages }))}</span>` +
          `<button type="button" data-step="-1" aria-label="${esc(P.previous)}"` +
          `${page === 0 ? " disabled" : ""}><ha-icon icon="mdi:chevron-left"></ha-icon></button>` +
          `<button type="button" data-step="1" aria-label="${esc(P.next)}"` +
          `${page >= pages - 1 ? " disabled" : ""}><ha-icon icon="mdi:chevron-right"></ha-icon></button>`;
      pager.hidden = !html;
      // Rewritten only when it changes, so a button keeps its focus.
      if (pager._html !== html) {
        pager.innerHTML = html;
        pager._html = html;
      }
      const focus = this._focusPager;
      if (focus && focus.bottom === bottom && html) {
        const buttons = [...pager.querySelectorAll("button[data-step]")];
        const wanted = buttons.find((b) => Number(b.dataset.step) === focus.step && !b.disabled)
          || buttons.find((b) => !b.disabled);
        wanted?.focus({ preventScroll: true });
      }
    }
    this._focusPager = null;
  }

  _render() {
    if (!this.shadowRoot || !this._config || !this._hass) return;
    const T = texts(this._hass);
    const stateObj = this._hass.states[this._config.entity];
    this._stateObj = stateObj;
    this._card.header = this._config.title || "";
    this._list.className = `games ${this._config.layout === "grid" ? "grid" : "list"}`;
    const all = stateObj?.attributes?.games;
    if (!stateObj || stateObj.state === "unavailable" || !Array.isArray(all)) {
      this._games = [];
      this._renderPager(0, 1, T);
      this._list.innerHTML = `<p class="empty">${esc(T.unavailable)}</p>`;
      return;
    }
    const kind = this._kind();
    const catalog = this._config.catalog || "";
    let games = catalog ? all.filter((game) => game.catalog === catalog) : all;
    const limit = Math.floor(Number(this._config.limit) || 0);
    if (limit > 0) games = games.slice(0, limit);
    const size = Math.floor(Number(this._config.page_size) || 0);
    const pages = size > 0 ? Math.max(1, Math.ceil(games.length / size)) : 1;
    this._page = Math.min(this._page, pages - 1);
    if (size > 0) games = games.slice(this._page * size, (this._page + 1) * size);
    this._games = games;
    this._renderPager(this._page, pages, T);
    if (!games.length) {
      const weeks = stateObj.attributes.window_weeks ?? "";
      const empty = kind === "new" && Number(weeks) === 1 ? T.emptyList.newOne : T.emptyList[kind];
      this._list.innerHTML = `<p class="empty">${esc(fill(empty, { weeks }))}</p>`;
      return;
    }
    this._list.innerHTML = listHtml(games, kind, T, this._hass, { catalog });
  }

  /* --- the dialog of a game --- */

  _watchContext() {
    const { listening, pending, error, override } = this._watch;
    return { watched: override ?? Boolean(this._current?.game.watched), listening, pending, error };
  }

  _renderWatch() {
    // Only the watch part of an open dialog: the pictures stay as they are.
    const block = this._current && this._dialog?.open ? this._dialog.querySelector(".remind") : null;
    if (!block) return;
    const focused = this.shadowRoot.activeElement?.dataset?.action === "watch";
    block.innerHTML = watchHtml(texts(this._hass), this._watchContext());
    if (focused) block.querySelector('[data-action="watch"]')?.focus({ preventScroll: true });
  }

  async _loadListening() {
    const game = this._current?.game;
    let listening = null;
    try {
      const status = await this._hass.callWS({ type: `${DOMAIN}/news_status` });
      listening = Boolean(status?.watchlist);
    } catch (err) {
      listening = null;
    }
    if (this._current?.game !== game) return;
    this._watch.listening = listening;
    this._renderWatch();
  }

  async _toggleWatch() {
    const game = this._current?.game;
    if (!game || this._watch.pending) return;
    const enabled = !this._watchContext().watched;
    Object.assign(this._watch, { pending: true, error: "" });
    this._renderWatch();
    let error = "";
    let watched = !enabled;
    try {
      const result = await this._hass.callWS({ type: `${DOMAIN}/set_watch`, game_id: game.id, enabled });
      watched = Boolean(result?.watched);
    } catch (err) {
      const W = texts(this._hass).watch;
      error = err?.code === "watchlist_full" ? W.full : W.failed;
    }
    if (this._current?.game !== game) return;
    Object.assign(this._watch, { pending: false, error, override: watched });
    this._renderWatch();
  }

  async _open(index) {
    const game = this._games[index];
    if (!game || !this._hass) return;
    this._current = { game, kind: this._kind() };
    this._resetWatch();
    // A watched title PlayStation Plus never had: there is nothing to ask for.
    const unknown = !game.catalog;
    const cached = detailsCache.get(game.id);
    this._renderDialog(cached || null, cached || unknown ? "done" : "loading");
    if (!this._dialog.open) this._dialog.showModal();
    this._loadListening();
    if (cached || unknown) return;
    let details = null;
    let state = "done";
    try {
      details = await this._hass.callWS({ type: `${DOMAIN}/game_details`, game_id: game.id });
      if (details?.complete) {
        detailsCache.set(game.id, details);
        if (detailsCache.size > DETAILS_CACHE_SIZE) {
          detailsCache.delete(detailsCache.keys().next().value);
        }
      }
    } catch (err) {
      state = "error";
    }
    if (this._current?.game !== game || !this._dialog.open) return;
    this._renderDialog(details, state);
  }

  _renderDialog(details, state) {
    const { game, kind } = this._current;
    this._dialog.innerHTML = dialogHtml(game, details, state, {
      kind, T: texts(this._hass), hass: this._hass, watch: this._watchContext(),
    });
    this._slide = 0;
    this._target = null;
    const slides = this._dialog.querySelector(".slides");
    if (slides) {
      slides.addEventListener("scroll", () => this._onScroll(), { passive: true });
      // A swipe or wheel takes over from a step that is still gliding.
      const forget = () => {
        this._target = null;
      };
      slides.addEventListener("scrollend", forget);
      slides.addEventListener("pointerdown", forget, { passive: true });
      slides.addEventListener("wheel", forget, { passive: true });
    }
    if (this._dialog.open) {
      // The new content replaced the focused button; keep keys working in the dialog.
      this._dialog.querySelector('[data-action="close"]')?.focus({ preventScroll: true });
    }
  }

  _step(delta) {
    const slides = this._dialog.querySelector(".slides");
    if (!slides) return;
    // While the slides still glide, the shown slide is the old one: count on from where
    // the last step goes, so quick clicks and key presses are not lost.
    const from = this._target ?? this._slide;
    const target = Math.min(slides.children.length - 1, Math.max(0, from + delta));
    this._target = target;
    slides.scrollTo({ left: target * slides.clientWidth });
  }

  _onScroll() {
    if (this._frame) return;
    this._frame = requestAnimationFrame(() => {
      this._frame = 0;
      const slides = this._dialog.querySelector(".slides");
      if (!slides || !slides.clientWidth) return;
      const count = slides.children.length;
      const index = Math.min(count - 1, Math.round(slides.scrollLeft / slides.clientWidth));
      if (index === this._target) this._target = null;
      if (index === this._slide) return;
      this._slide = index;
      const counter = this._dialog.querySelector(".counter");
      if (counter) counter.textContent = `${index + 1} / ${count}`;
      const prev = this._dialog.querySelector(".nav.prev");
      const next = this._dialog.querySelector(".nav.next");
      if (prev) prev.disabled = index === 0;
      if (next) next.disabled = index === count - 1;
    });
  }

  _onDialogClick(ev) {
    if (ev.target === this._dialog) {
      // A click on the backdrop, outside the dialog's box.
      this._dialog.close();
      return;
    }
    const button = ev.target.closest("[data-action]");
    const action = button?.dataset.action;
    if (action === "close") this._dialog.close();
    else if (action === "watch") this._toggleWatch();
    else if (action === "prev") this._step(-1);
    else if (action === "next") this._step(1);
    else if (action === "more") {
      const open = this._dialog.querySelector(".description").classList.toggle("clamped") === false;
      const D = texts(this._hass).details;
      button.textContent = open ? D.less : D.more;
    }
  }

  _onDialogKey(ev) {
    if (ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") return;
    ev.preventDefault();
    this._step(ev.key === "ArrowLeft" ? -1 : 1);
  }

  static getStubConfig(hass) {
    const own = ownEntities(hass) || {};
    return { entity: own["sensor.new_games"] || own["sensor.monthly_games"] || "" };
  }

  static getConfigForm() {
    const T = TEXT[(document.documentElement.lang || "en").split("-")[0]] || TEXT.en;
    const F = T.form;
    const select = (options) => ({ select: { mode: "dropdown", options } });
    const number = { number: { min: 1, max: 50, mode: "box" } };
    return {
      schema: [
        {
          name: "entity",
          required: true,
          selector: { entity: { filter: { integration: DOMAIN, domain: "sensor" } } },
        },
        {
          type: "grid",
          name: "",
          schema: [
            {
              name: "layout",
              selector: select([{ value: "list", label: F.list }, { value: "grid", label: F.grid }]),
            },
            { name: "catalog", selector: select(catalogOptions(T)) },
            { name: "limit", selector: number },
            { name: "page_size", selector: number },
          ],
        },
        { name: "title", selector: { text: {} } },
      ],
      computeLabel: (schema) => F[schema.name],
    };
  }
}

/* --- search card: all games of the plan, with filters ------------------------------ */

// Home Assistant filters and counts (websocket command search); the card keeps what was
// chosen in this browser, so every device has its own search.
const SEARCH_PAGE = 20;
const SEARCH_DELAY = 300;
const SEARCH_MAX_QUERY = 100;
const SEARCH_SORTS = ["added", "title", "released"];
const SEARCH_GROUPS = ["catalog", "status", "platform", "genre", "age", "flags"];
// Open at first: the filters a search most often starts with.
const SEARCH_OPEN = ["catalog", "platform", "genre"];
// A filter with more values than this lists the first ones; a box narrows the list.
const SEARCH_SHOWN = 12;

function facetLabel(group, value, T) {
  // How a value of a filter reads; the values themselves are keys or names.
  const names = {
    catalog: T.catalog,
    status: { available: T.available, new: T.newBadge, coming: T.coming },
    flags: { streaming: T.streaming, watched: T.watchlist },
  };
  return names[group]?.[value] || value;
}

function facetOptions(group, facets, state, T, hass) {
  // The buttons of one filter, and the button that shows all of a long one. Values are
  // addressed by their place in the answer, never by their text.
  const values = facets?.[group] || [];
  const chosen = new Set(state.filters[group] || []);
  const many = values.length > SEARCH_SHOWN;
  const narrow = (state.narrow[group] || "").trim().toLocaleLowerCase();
  let shown = values.map(([value, n], index) => ({ value, n, index }));
  if (many) {
    // A long filter leaves out the values no game would show, unless they are chosen.
    shown = shown.filter((v) => v.n > 0 || chosen.has(v.value));
    if (narrow) {
      shown = shown.filter((v) =>
        facetLabel(group, v.value, T).toLocaleLowerCase().includes(narrow));
    }
  }
  const total = shown.length;
  const expanded = Boolean(state.expanded[group]) || Boolean(narrow);
  if (many && !expanded && total > SEARCH_SHOWN) {
    shown = [
      ...shown.slice(0, SEARCH_SHOWN),
      ...shown.slice(SEARCH_SHOWN).filter((v) => chosen.has(v.value)),
    ];
  }
  const options = shown
    .map(({ value, n, index }) => {
      const on = chosen.has(value);
      return (
        `<button type="button" class="opt" data-group="${group}" data-index="${index}" ` +
        `aria-pressed="${on}"${!on && n === 0 ? " disabled" : ""}>` +
        `<span class="label">${esc(facetLabel(group, value, T))}</span>` +
        `<span class="n">${esc(formatNumber(n, hass, 0))}</span></button>`
      );
    })
    .join("");
  const more = many && !narrow && total > SEARCH_SHOWN
    ? `<button type="button" class="more" data-group="${group}">` +
      `${esc(expanded ? T.search.showFewer : fill(T.search.showAll, { n: total }))}</button>`
    : "";
  return { options, more };
}

function facetsHtml(facets, state, T, hass) {
  // Every filter as a group that opens and closes; a long one has a box to narrow it.
  return SEARCH_GROUPS.filter((group) => facets?.[group]?.length)
    .map((group) => {
      const count = (state.filters[group] || []).length;
      const open = state.open[group] ?? (SEARCH_OPEN.includes(group) || count > 0);
      const { options, more } = facetOptions(group, facets, state, T, hass);
      const box = facets[group].length > SEARCH_SHOWN
        ? `<input type="search" class="narrow" data-group="${group}" autocomplete="off" ` +
          `placeholder="${esc(T.search.narrow)}" aria-label="${esc(T.search.narrow)}" ` +
          `value="${esc(state.narrow[group] || "")}">`
        : "";
      return (
        `<details class="group" data-group="${group}"${open ? " open" : ""}>` +
        `<summary data-group="${group}"><span>${esc(T.search.groups[group])}</span>` +
        (count ? `<span class="badge">${count}</span>` : "") +
        `</summary><div class="group-body">${box}<div class="opts">${options}</div>` +
        `<div class="more-slot">${more}</div></div></details>`
      );
    })
    .join("");
}

function activeItems(filters) {
  // The chosen values, filter by filter, in the order of the filters.
  const items = [];
  for (const group of SEARCH_GROUPS) {
    for (const value of filters[group] || []) items.push({ group, value });
  }
  return items;
}

function activeHtml(items, T) {
  if (!items.length) return "";
  return (
    items
      .map((item, index) => {
        const label = facetLabel(item.group, item.value, T);
        return (
          `<button type="button" class="chosen" data-active="${index}" ` +
          `title="${esc(T.search.groups[item.group])}" ` +
          `aria-label="${esc(fill(T.search.remove, { value: label }))}">` +
          `<span>${esc(label)}</span><ha-icon icon="mdi:close" aria-hidden="true"></ha-icon></button>`
        );
      })
      .join("") + `<button type="button" class="reset">${esc(T.search.reset)}</button>`
  );
}

const SEARCH_STYLE = `
  .bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; padding: 12px 12px 4px; }
  .query {
    flex: 1 1 260px; display: flex; align-items: center; gap: 6px; min-height: 44px;
    padding: 0 4px 0 12px; border-radius: 22px; border: 1px solid var(--divider-color);
    color: var(--secondary-text-color);
  }
  .query:focus-within { border-color: var(--primary-color); }
  .query input {
    all: unset; flex: 1; min-width: 0; padding: 10px 0; color: var(--primary-text-color);
  }
  .query input::placeholder { color: var(--secondary-text-color); }
  .query input::-webkit-search-cancel-button { display: none; }
  .query button.clear, .chosen, .reset, .more {
    all: unset; box-sizing: border-box; cursor: pointer; -webkit-tap-highlight-color: transparent;
  }
  .query button.clear {
    display: inline-flex; align-items: center; justify-content: center; width: 36px; height: 36px;
    border-radius: 50%; color: var(--primary-text-color);
  }
  .query button.clear[hidden] { display: none; }
  .query button.clear:hover { background: var(--secondary-background-color); }
  .sort {
    display: inline-flex; align-items: center; gap: 6px; margin-left: auto; min-width: 0;
    color: var(--secondary-text-color); font-size: 0.9em;
  }
  /* A phone: filters and order share the row below the text; the select says what it is. */
  @container (max-width: 479px) {
    .sort-label {
      position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%);
      white-space: nowrap;
    }
  }
  .sort select {
    min-width: 0; max-width: 100%;
    font: inherit; font-size: 1em; color: var(--primary-text-color); min-height: 40px; padding: 6px 10px;
    border-radius: 10px; border: 1px solid var(--divider-color);
    background: var(--card-background-color, var(--ha-card-background, transparent));
  }
  button.toggle.panel-toggle[aria-expanded="true"] {
    background: var(--secondary-background-color); border-color: var(--primary-color);
  }
  .badge {
    box-sizing: border-box; display: inline-flex; align-items: center; justify-content: center;
    min-width: 20px; height: 20px; padding: 0 6px; border-radius: 10px; font-size: 0.75em;
    font-weight: 600; background: var(--primary-color); color: var(--text-primary-color, #fff);
  }
  .badge[hidden] { display: none; }
  .active { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; padding: 6px 12px 0; }
  .active[hidden] { display: none; }
  .chosen {
    display: inline-flex; align-items: center; gap: 4px; min-height: 32px; padding: 2px 6px 2px 12px;
    border-radius: 16px; font-size: 0.88em; background: var(--primary-color);
    color: var(--text-primary-color, #fff); max-width: 100%;
  }
  .chosen span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .chosen ha-icon { --mdc-icon-size: 16px; flex: none; }
  .reset, .more { color: var(--primary-color); font-weight: 500; font-size: 0.9em; padding: 6px 6px; }
  .layout { padding: 4px 4px 8px; }
  .facets { display: none; padding: 4px 8px 8px; }
  .layout.open .facets { display: block; }
  .group { border-bottom: 1px solid var(--divider-color); }
  .group summary {
    display: flex; align-items: center; gap: 8px; min-height: 44px; padding: 0 4px;
    cursor: pointer; font-weight: 500; list-style: none; -webkit-tap-highlight-color: transparent;
  }
  .group summary::-webkit-details-marker { display: none; }
  .group summary::after {
    content: ""; margin-left: auto; width: 7px; height: 7px; border: solid var(--secondary-text-color);
    border-width: 0 2px 2px 0; transform: translateY(-2px) rotate(45deg);
  }
  .group[open] summary::after { transform: translateY(2px) rotate(-135deg); }
  .group summary:focus-visible { outline: 2px solid var(--primary-color); border-radius: 6px; }
  .opts { display: flex; flex-wrap: wrap; gap: 6px; padding: 0 0 8px; }
  .opt {
    all: unset; box-sizing: border-box; display: inline-flex; align-items: center; gap: 6px;
    max-width: 100%; min-height: 34px; padding: 4px 12px; border-radius: 17px; cursor: pointer;
    border: 1px solid var(--divider-color); font-size: 0.9em; color: var(--primary-text-color);
    -webkit-tap-highlight-color: transparent;
  }
  .opt:hover { background: var(--secondary-background-color); }
  .opt .label { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .opt .n { color: var(--secondary-text-color); font-size: 0.85em; font-variant-numeric: tabular-nums; }
  .opt[aria-pressed="true"] {
    background: var(--primary-color); border-color: var(--primary-color);
    color: var(--text-primary-color, #fff);
  }
  .opt[aria-pressed="true"] .n { color: inherit; opacity: 0.85; }
  .opt[disabled] { opacity: 0.45; cursor: default; background: none; }
  .opt:focus-visible, .chosen:focus-visible, .reset:focus-visible, .more:focus-visible,
  .query button.clear:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .more { display: inline-block; padding: 0 0 10px; }
  .narrow {
    box-sizing: border-box; width: 100%; margin: 0 0 8px; padding: 8px 12px; border-radius: 10px;
    border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color);
    font: inherit; font-size: 0.9em;
  }
  .narrow:focus { outline: none; border-color: var(--primary-color); }
  .apply {
    all: unset; box-sizing: border-box; display: block; width: 100%; margin: 12px 0 4px;
    padding: 10px 16px; border-radius: 20px; text-align: center; cursor: pointer; font-weight: 500;
    background: var(--primary-color); color: var(--text-primary-color, #fff);
    -webkit-tap-highlight-color: transparent;
  }
  .apply:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .apply:empty { display: none; }
  .results { min-width: 0; container-type: inline-size; }
  .head {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    min-height: 44px; padding: 0 8px 0 12px;
  }
  .head .pager { padding: 0; }
  .count { color: var(--secondary-text-color); font-size: 0.9em; font-variant-numeric: tabular-nums; }
  /* Wide cards: the filters stand in a column beside the games, always open. */
  @container (min-width: 860px) {
    .layout {
      display: grid; grid-template-columns: 290px minmax(0, 1fr); gap: 0 12px; align-items: start;
    }
    .facets { display: block; }
    button.toggle.panel-toggle, .apply { display: none; }
  }
`;

const SEARCH_STORAGE = `${DOMAIN}.search`;

class PlaystationPlusSearchCard extends PlaystationPlusGamesCard {
  constructor() {
    super();
    this._search = {
      query: "", filters: {}, sort: "added", page: 0, open: {}, expanded: {}, narrow: {},
      panel: false,
    };
    this._result = null;
    this._facets = null;
    this._request = 0;
    this._loading = false;
    this._failed = false;
    this._timer = 0;
    this._started = false;
    this._sensors = [];
    this._sensorIds = [];
    this._sensorsFor = undefined;
    this._stored = false;
    this._active = [];
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("entity is required");
    this._config = { layout: "list", ...config, kind: "search" };
    this._sensorsFor = undefined;
    this._render();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    if (!this._config) return;
    const language = !previous || languageOf(previous) !== languageOf(hass);
    this._restore();
    if (language) this._renderStatic();
    // A sensor of the integration that changes may change the answer (the lists, the catalog, the
    // watchlist): the search is asked again, on the page it is on.
    const sensors = this._sensorStates();
    const changed = !this._started || sensors.some((s, i) => s !== this._sensors[i]);
    this._sensors = sensors;
    if (changed) {
      this._started = true;
      this._fetch();
    }
    if (language) {
      this._render();
      this._renderWatch();
    }
  }

  _sensorStates() {
    // The states of the integration's sensors; their list is found again when the registry changes.
    const hass = this._hass;
    if (this._sensorsFor !== hass.entities) {
      this._sensorsFor = hass.entities;
      const ids = Object.values(ownEntities(hass) || {}).filter((id) => id.startsWith("sensor."));
      this._sensorIds = ids.length ? ids.sort() : [this._config.entity];
      this._sensors = [];
    }
    return this._sensorIds.map((entityId) => hass.states[entityId]);
  }

  get hass() {
    return this._hass;
  }

  getCardSize() {
    return 12;
  }

  getGridOptions() {
    return { columns: "full", min_columns: 6 };
  }

  _kind() {
    return "search";
  }

  _template() {
    return (
      `<style>${CARD_STYLE}${SEARCH_STYLE}</style><ha-card>` +
      `<div class="bar"><div class="query"><ha-icon icon="mdi:magnify" aria-hidden="true"></ha-icon>` +
      `<input type="search" class="text" enterkeyhint="search" autocomplete="off" spellcheck="false" ` +
      `maxlength="${SEARCH_MAX_QUERY}">` +
      `<button type="button" class="clear" hidden><ha-icon icon="mdi:close"></ha-icon></button></div>` +
      `<button type="button" class="toggle panel-toggle" aria-expanded="false" aria-controls="psp-facets">` +
      `<ha-icon icon="mdi:filter-variant"></ha-icon><span class="panel-label"></span>` +
      `<span class="badge" hidden></span></button>` +
      `<label class="sort"><span class="sort-label"></span><select></select></label></div>` +
      `<div class="active" hidden></div>` +
      `<div class="layout"><div class="facets" id="psp-facets"><div class="groups"></div>` +
      `<button type="button" class="apply"></button></div><div class="results">` +
      `<div class="head"><span class="count" aria-live="polite"></span>` +
      `<div class="pager top" hidden></div></div>` +
      `<div class="games list"></div><div class="pager bottom" hidden></div></div></div>` +
      `</ha-card><dialog aria-labelledby="psp-title"></dialog>`
    );
  }

  _wire() {
    const root = this.shadowRoot;
    this._text = root.querySelector("input.text");
    this._clear = root.querySelector("button.clear");
    this._sortSelect = root.querySelector(".sort select");
    this._panelToggle = root.querySelector(".panel-toggle");
    this._badge = root.querySelector(".panel-toggle .badge");
    this._layout = root.querySelector(".layout");
    this._facetsEl = root.querySelector(".facets .groups");
    this._apply = root.querySelector("button.apply");
    this._activeEl = root.querySelector(".active");
    this._countEl = root.querySelector(".count");
    this._text.addEventListener("input", () => this._onText(false));
    this._text.addEventListener("keydown", (ev) => {
      if (ev.key !== "Enter") return;
      ev.preventDefault();
      this._onText(true);
    });
    this._clear.addEventListener("click", () => {
      this._text.value = "";
      this._onText(true);
      this._text.focus();
    });
    this._sortSelect.addEventListener("change", () => {
      this._search.sort = this._sortSelect.value;
      this._changed();
    });
    this._panelToggle.addEventListener("click", () => {
      this._search.panel = !this._search.panel;
      this._renderPanel();
    });
    // Below the filters on a narrow card: closes them and goes to the games.
    this._apply.addEventListener("click", () => {
      this._search.panel = false;
      this._renderPanel();
      this._panelToggle.focus({ preventScroll: true });
      const top = this._card.getBoundingClientRect().top;
      if (top < 0) this._card.scrollIntoView({ block: "start", behavior: "smooth" });
    });
    this._facetsEl.addEventListener("click", (ev) => this._onFacetClick(ev));
    this._facetsEl.addEventListener("input", (ev) => {
      const box = ev.target.closest("input.narrow");
      if (!box) return;
      this._search.narrow[box.dataset.group] = box.value;
      this._renderGroup(box.dataset.group);
    });
    // "toggle" does not bubble: caught on its way down.
    this._facetsEl.addEventListener(
      "toggle",
      (ev) => {
        const group = ev.target?.dataset?.group;
        if (group && ev.target.tagName === "DETAILS") this._search.open[group] = ev.target.open;
      },
      true,
    );
    this._activeEl.addEventListener("click", (ev) => this._onActiveClick(ev));
    this._renderStatic();
    this._renderPanel();
  }

  /* --- what was chosen, kept per browser --- */

  _restore() {
    if (this._stored) return;
    this._stored = true;
    try {
      const saved = JSON.parse(window.localStorage.getItem(SEARCH_STORAGE) || "null");
      if (saved && typeof saved === "object") {
        if (typeof saved.query === "string") this._search.query = saved.query.slice(0, SEARCH_MAX_QUERY);
        if (SEARCH_SORTS.includes(saved.sort)) this._search.sort = saved.sort;
        const filters = {};
        for (const group of SEARCH_GROUPS) {
          const values = saved.filters?.[group];
          if (!Array.isArray(values)) continue;
          const kept = values.filter((v) => typeof v === "string").slice(0, 100);
          if (kept.length) filters[group] = kept;
        }
        this._search.filters = filters;
      }
    } catch (err) {
      // No storage (a private window) or a broken entry: the search starts empty.
    }
    this._syncInputs();
  }

  _save() {
    const { query, filters, sort } = this._search;
    try {
      window.localStorage.setItem(SEARCH_STORAGE, JSON.stringify({ query, filters, sort }));
    } catch (err) {
      // Without storage the search is kept only while the page is open.
    }
  }

  /* --- changes --- */

  _onText(now) {
    const value = this._text.value.slice(0, SEARCH_MAX_QUERY);
    this._clear.hidden = !value;
    clearTimeout(this._timer);
    const run = () => {
      if (value === this._search.query) return;
      this._search.query = value;
      this._changed();
    };
    if (now) run();
    else this._timer = setTimeout(run, SEARCH_DELAY);
  }

  _changed() {
    // Other filters start on the first page.
    this._search.page = 0;
    this._save();
    this._fetch();
    this._renderActive();
  }

  _toggleValue(group, value) {
    const values = new Set(this._search.filters[group] || []);
    if (values.has(value)) values.delete(value);
    else values.add(value);
    const filters = { ...this._search.filters };
    if (values.size) filters[group] = [...values];
    else delete filters[group];
    this._search.filters = filters;
    // Pressed at once; the numbers follow with the answer.
    this._renderFacets();
    this._changed();
  }

  _onFacetClick(ev) {
    const option = ev.target.closest("button.opt");
    if (option) {
      if (option.disabled) return;
      const value = this._facets?.[option.dataset.group]?.[Number(option.dataset.index)];
      if (value) this._toggleValue(option.dataset.group, value[0]);
      return;
    }
    const more = ev.target.closest("button.more");
    if (more) {
      const group = more.dataset.group;
      this._search.expanded[group] = !this._search.expanded[group];
      this._renderGroup(group);
    }
  }

  _onActiveClick(ev) {
    if (ev.target.closest("button.reset")) {
      this._search.filters = {};
      this._renderFacets();
      this._changed();
      this._text.focus({ preventScroll: true });
      return;
    }
    const chip = ev.target.closest("button[data-active]");
    const item = chip ? this._active[Number(chip.dataset.active)] : null;
    if (!item) return;
    const index = Number(chip.dataset.active);
    this._toggleValue(item.group, item.value);
    // The focus goes to the next value that stays chosen, else to the text.
    const chips = [...this._activeEl.querySelectorAll("button[data-active]")];
    (chips[Math.min(index, chips.length - 1)] || this._text).focus({ preventScroll: true });
  }

  _turn(step, fromBottom) {
    this._search.page = Math.max(0, this._search.page + step);
    this._focusPager = { bottom: fromBottom, step };
    this._fetch();
    this._render();
    this._toTop(fromBottom);
  }

  async _fetch() {
    if (!this._hass || !this._config) return;
    const search = this._search;
    const request = ++this._request;
    this._loading = true;
    this._renderLoading();
    const filters = {};
    for (const group of SEARCH_GROUPS) {
      if (search.filters[group]?.length) filters[group] = search.filters[group];
    }
    const message = {
      type: `${DOMAIN}/search`,
      query: search.query,
      filters,
      sort: search.sort,
      offset: search.page * SEARCH_PAGE,
      limit: SEARCH_PAGE,
    };
    let result = null;
    try {
      result = await this._hass.callWS(message);
    } catch (err) {
      result = null;
    }
    // A newer search is on its way: this answer is too old.
    if (request !== this._request) return;
    this._loading = false;
    this._failed = !result;
    if (result?.facets) {
      this._facets = result.facets;
      this._renderFacets();
    }
    if (result && result.total > 0 && result.offset >= result.total) {
      // The filters left fewer pages: to the last one.
      search.page = Math.ceil(result.total / SEARCH_PAGE) - 1;
      this._fetch();
      return;
    }
    if (result) this._result = result;
    this._render();
  }

  /* --- drawing --- */

  _renderStatic() {
    // The parts that only change with the language.
    if (!this._text || !this._hass) return;
    const S = texts(this._hass).search;
    this._text.placeholder = S.placeholder;
    this._text.setAttribute("aria-label", S.label);
    this._clear.setAttribute("aria-label", S.clear);
    this.shadowRoot.querySelector(".panel-label").textContent = S.filters;
    this.shadowRoot.querySelector(".sort-label").textContent = S.sort;
    this._sortSelect.innerHTML = SEARCH_SORTS.map(
      (key) => `<option value="${key}">${esc(S.sorts[key])}</option>`,
    ).join("");
    this._syncInputs();
    this._renderFacets();
    this._renderActive();
  }

  _syncInputs() {
    if (!this._text) return;
    if (this.shadowRoot.activeElement !== this._text) this._text.value = this._search.query;
    this._clear.hidden = !this._text.value;
    this._sortSelect.value = this._search.sort;
  }

  _renderPanel() {
    if (!this._layout) return;
    this._layout.classList.toggle("open", this._search.panel);
    this._panelToggle.setAttribute("aria-expanded", String(this._search.panel));
  }

  _focusInfo() {
    // Which part of the filters has the focus, to give it back after they are drawn again.
    const active = this.shadowRoot?.activeElement;
    if (!active || !this._facetsEl?.contains(active)) return null;
    return {
      group: active.dataset.group || active.closest("details")?.dataset.group,
      index: active.dataset.index,
      part: active.classList.contains("narrow") ? "narrow"
        : active.classList.contains("more") ? "more"
        : active.tagName === "SUMMARY" ? "summary" : "opt",
      start: active.selectionStart,
      end: active.selectionEnd,
    };
  }

  _restoreFocus(focus) {
    if (!focus?.group) return;
    const scope = this._facetsEl.querySelector(`details[data-group="${focus.group}"]`);
    if (!scope) return;
    let target = null;
    if (focus.part === "narrow") target = scope.querySelector("input.narrow");
    else if (focus.part === "more") target = scope.querySelector("button.more");
    else if (focus.part === "opt") {
      target = scope.querySelector(`button.opt[data-index="${Number(focus.index)}"]`);
    }
    target = target || scope.querySelector("summary");
    target.focus({ preventScroll: true });
    if (focus.part === "narrow" && typeof focus.start === "number") {
      target.setSelectionRange(focus.start, focus.end);
    }
  }

  _renderFacets() {
    if (!this._facetsEl || !this._hass) return;
    const focus = this._focusInfo();
    this._facetsEl.innerHTML = this._facets
      ? facetsHtml(this._facets, this._search, texts(this._hass), this._hass)
      : "";
    this._restoreFocus(focus);
  }

  _renderGroup(group) {
    const scope = this._facetsEl?.querySelector(`details[data-group="${group}"]`);
    if (!scope || !this._facets) return;
    const focus = this._focusInfo();
    const { options, more } = facetOptions(
      group, this._facets, this._search, texts(this._hass), this._hass,
    );
    scope.querySelector(".opts").innerHTML = options;
    scope.querySelector(".more-slot").innerHTML = more;
    if (focus?.part !== "narrow") this._restoreFocus(focus);
  }

  _renderActive() {
    if (!this._activeEl || !this._hass) return;
    const T = texts(this._hass);
    const items = activeItems(this._search.filters);
    this._active = items;
    this._badge.hidden = !items.length;
    this._badge.textContent = String(items.length);
    const html = activeHtml(items, T);
    this._activeEl.hidden = !html;
    if (this._activeEl._html !== html) {
      this._activeEl.innerHTML = html;
      this._activeEl._html = html;
    }
  }

  _renderLoading() {
    if (!this._list) return;
    this._list.classList.toggle("loading", this._loading);
    this._list.setAttribute("aria-busy", String(this._loading));
  }

  _render() {
    if (!this.shadowRoot || !this._config || !this._hass || !this._countEl) return;
    const T = texts(this._hass);
    this._card.header = this._config.title || "";
    this._list.className = `games ${this._config.layout === "grid" ? "grid" : "list"}`;
    this._renderLoading();
    this._renderActive();
    const result = this._result;
    if (!result) {
      this._games = [];
      this._renderPager(0, 1, T);
      this._countEl.textContent = "";
      this._list.innerHTML = this._failed ? `<p class="empty">${esc(T.search.failed)}</p>` : "";
      return;
    }
    const pages = Math.max(1, Math.ceil(result.total / SEARCH_PAGE));
    const page = Math.min(this._search.page, pages - 1);
    const total = formatNumber(result.total, this._hass, 0);
    this._countEl.textContent = result.total === 1
      ? T.search.resultsOne
      : fill(T.search.results, { n: total });
    this._apply.textContent = fill(T.search.showResults, { n: total });
    this._renderPager(page, pages, T);
    if (this._failed) {
      this._games = [];
      this._list.innerHTML = `<p class="empty">${esc(T.search.failed)}</p>`;
      return;
    }
    this._games = result.games || [];
    if (!this._games.length) {
      this._list.innerHTML = `<p class="empty">${esc(T.emptyList.search)}</p>`;
      return;
    }
    this._list.innerHTML = listHtml(this._games, "search", T, this._hass);
  }

  static getStubConfig(hass) {
    return { entity: ownEntities(hass)?.["sensor.monthly_games"] || "" };
  }

  static getConfigForm() {
    const language = (document.documentElement.lang || "en").split("-")[0];
    const F = (TEXT[language] || TEXT.en).form;
    return {
      schema: [
        {
          name: "entity",
          required: true,
          selector: { entity: { filter: { integration: DOMAIN, domain: "sensor" } } },
        },
        { name: "title", selector: { text: {} } },
      ],
      computeLabel: (schema) => (schema.name === "entity" ? F.anchor : F[schema.name]),
    };
  }
}

/* --- footer card: links to support the project ---------------------------------- */

// Octicons' heart-fill (MIT, GitHub Inc.), as on the button of the README.
const HEART =
  "M7.655 14.916v-.001h-.002l-.006-.003-.018-.01a22.066 22.066 0 0 1-3.744-2.584C2.045 " +
  "10.731 0 8.35 0 5.5 0 2.836 2.086 1 4.25 1 5.797 1 7.153 1.802 8 3.02 8.847 1.802 10.203 " +
  "1 11.75 1 13.914 1 16 2.836 16 5.5c0 2.85-2.044 5.231-3.886 6.818a22.094 22.094 0 0 " +
  "1-3.433 2.48 20.11 20.11 0 0 1-.31.17l-.018.01-.008.004a.75.75 0 0 1-.69 0Z";

function supportHtml(T) {
  // The two buttons of the README, drawn here: the dashboard loads nothing from other sites.
  const link = (key, icon) =>
    `<a class="sponsor ${key}" href="${SUPPORT_LINKS[key]}" target="_blank" ` +
    `rel="noreferrer noopener">${icon}${esc(T.support[key])}</a>`;
  return (
    `<div class="support">` +
    link("github", `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="${HEART}"/></svg>`) +
    link("kofi", `<ha-icon icon="mdi:coffee" aria-hidden="true"></ha-icon>`) +
    `</div>`
  );
}

const SUPPORT_STYLE = `
  :host { display: block; }
  .support {
    display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
    gap: 10px 12px; padding: 18px 8px 6px; border-top: 1px solid var(--divider-color);
  }
  .sponsor {
    box-sizing: border-box; display: inline-flex; align-items: center; gap: 8px;
    height: 30px; padding: 0 14px 0 12px; border-radius: 8px; white-space: nowrap;
    color: #202020; text-decoration: none; font-size: 15px; font-weight: 600; line-height: 1;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial,
      sans-serif;
  }
  .sponsor:hover { filter: brightness(1.07); }
  .sponsor:focus-visible { outline: 2px solid var(--primary-color); outline-offset: 2px; }
  .github { background: #ea4aaa; }
  .github svg { width: 19px; height: 19px; fill: #fff; }
  .kofi { background: #72a4f2; }
  .kofi ha-icon { --mdc-icon-size: 20px; color: #fff; }
`;

class PlaystationPlusSupportCard extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
  }

  set hass(hass) {
    const T = texts(hass);
    if (this._texts === T) return; // drawn once per language
    this._texts = T;
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${SUPPORT_STYLE}</style>${supportHtml(T)}`;
  }

  getCardSize() {
    return 1;
  }

  getGridOptions() {
    return { columns: "full", rows: "auto" };
  }
}

// Building blocks, for the tests of this file.
PlaystationPlusGamesCard.render = {
  listHtml, dialogHtml, detailParts, statusText, watchHtml, sized, esc, texts, supportHtml,
  daysText, formatDate, languages: Object.keys(TEXT), all: TEXT,
  facetsHtml, facetLabel, activeHtml, activeItems,
  searchGroups: SEARCH_GROUPS, searchSorts: SEARCH_SORTS,
};

/* --- registration ----------------------------------------------------------------- */

const DOCUMENTATION = "https://github.com/DarthSonic/ha-playstation-plus#dashboard";

if (!customElements.get(CARD_TYPE)) {
  customElements.define(CARD_TYPE, PlaystationPlusGamesCard);
  customElements.define(SEARCH_TYPE, PlaystationPlusSearchCard);
  // Not in the card picker: it is the footer of the dashboard.
  customElements.define(SUPPORT_TYPE, PlaystationPlusSupportCard);
  customElements.define("ll-strategy-dashboard-playstation-plus", PlaystationPlusDashboardStrategy);
  window.customCards = window.customCards || [];
  window.customCards.push(
    {
      type: CARD_TYPE,
      name: "PlayStation Plus games",
      description: "A list or cover grid of PlayStation Plus games; a click opens the details.",
      preview: true,
      documentationURL: DOCUMENTATION,
    },
    {
      type: SEARCH_TYPE,
      name: "PlayStation Plus search",
      description: "Searches all games of your PlayStation Plus plan, with filters.",
      preview: false,
      documentationURL: DOCUMENTATION,
    },
  );
  window.customStrategies = window.customStrategies || [];
  window.customStrategies.push({
    type: "playstation-plus",
    strategyType: "dashboard",
    name: "PlayStation Plus",
    description: "Monthly games, new, coming and removed games, a search and, if set up, your PlayStation.",
    documentationURL: DOCUMENTATION,
  });
}

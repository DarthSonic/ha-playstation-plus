# PlayStation Plus pour Home Assistant

[English](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.md) · [Deutsch](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.de.md) · **Français** · [Español](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.es.md) · [Italiano](https://github.com/DarthSonic/ha-playstation-plus/blob/main/README.it.md)

Sachez quels jeux PlayStation Plus apporte chaque mois, jusqu'à quand récupérer les jeux mensuels et quand
un jeu que vous attendez arrive. Un tableau de bord prêt à l'emploi les affiche avec leur jaquette, et une
recherche parcourt tout le catalogue de votre abonnement.

<!-- ha-marketplace:exclude-start -->
[![Ouvrez votre instance Home Assistant et ce dépôt dans le Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=DarthSonic&repository=ha-playstation-plus&category=integration)
<!-- ha-marketplace:exclude-end -->
[![Ouvrez votre instance Home Assistant et configurez PlayStation Plus.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_plus)
[![Ouvrez votre instance Home Assistant et importez le blueprint de notification.](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDarthSonic%2Fha-playstation-plus%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fplaystation_plus%2Fplaystation_plus_news.yaml)

![La vue Nouveautés du tableau de bord : les jeux mensuels avec les jours restants, et les nouveaux jeux du catalogue de jeux et du catalogue des classiques](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/dashboard.jpg)

> [!TIP]
> **Gratuit et open source.** Si l'intégration vous est utile, vous pouvez soutenir son développement, sur GitHub ou, sans compte, sur Ko-fi :
>
> [![Sponsor me on GitHub](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/sponsor-github.svg)](https://github.com/sponsors/DarthSonic) [![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/darthsonic)

- **Ni compte ni clé d'API.** L'intégration lit ce que Sony montre à tout le monde : le PlayStation Store, playstation.com et le PlayStation Blog.
- **Pour votre pays et votre abonnement.** Essential, Extra ou Premium : capteurs, calendrier, notifications et tableau de bord affichent les jeux de votre abonnement, dans le store de votre pays.
- **Ne manquez plus un jeu mensuel.** Le dernier jour pour les récupérer est un capteur et un événement du calendrier, et un rappel arrive quelques jours avant.
- **Liste de suivi.** Suivez des jeux depuis le tableau de bord, ou saisissez n'importe quel titre dans la liste de tâches, même absent de PlayStation Plus. Vous apprenez quand il est annoncé, arrive ou est retiré.
- **Des notifications partout.** Un blueprint envoie les nouveautés aux téléphones (avec jaquette et lien vers le store), aux entités de notification, aux téléviseurs, à Alexa, en synthèse vocale, en notification persistante ou à vos propres actions.
- **Tableau de bord inclus.** Il est dans la barre latérale dès la configuration : des listes avec jaquettes, une fenêtre de détails avec captures d'écran et une recherche avec filtres par catalogue, plateforme, genre, classification et streaming.
- **Mieux avec l'intégration PlayStation Network.** Si vous l'utilisez, le tableau de bord gagne une vue avec vos trophées, vos amis et votre console.
- **En cinq langues.** Français, anglais, allemand, espagnol et italien. Les corrections sont les bienvenues dans une [issue](https://github.com/DarthSonic/ha-playstation-plus/issues).

Nécessite Home Assistant 2026.11 ou plus récent.

**Vous jouez aussi sur Xbox ou PC ?** [Xbox Game Pass pour Home Assistant](https://github.com/DarthSonic/ha-game-pass) fait la même chose pour les jeux du Game Pass.

**Le PlayStation Network est en panne ?** [PSN Status pour Home Assistant](https://github.com/DarthSonic/ha-psn-status) affiche l'état de tous les services PSN et signale les pannes.

**Le réseau Xbox est en panne ?** [Xbox Status pour Home Assistant](https://github.com/DarthSonic/ha-xbox-status) affiche l'état de tous les services Xbox et signale les pannes.

## Installation

**Marketplace :** utilisez le premier bouton ci-dessus, ou ouvrez *Paramètres → Marketplace* et
ajoutez `https://github.com/DarthSonic/ha-playstation-plus` comme dépôt personnalisé de type *Intégration*. Le Marketplace demande
d'abord de connecter un compte GitHub. Installez ensuite *PlayStation Plus* et redémarrez
Home Assistant.

**À la main :** copiez `custom_components/playstation_plus` dans le dossier `custom_components` de votre
configuration et redémarrez Home Assistant.

## Configuration

*Paramètres → Appareils et services → Ajouter une intégration → PlayStation Plus*, ou le deuxième bouton ci-dessus.

| Champ | Effet |
| --- | --- |
| Store (langue et pays) | Par exemple `fr-FR` ou `fr-BE`. Les titres, les prix et les jeux proposés en dépendent. |
| Votre abonnement | Essential affiche les jeux mensuels, Extra ajoute le catalogue de jeux, Premium aussi le catalogue des classiques. Sony n'indique pas à l'intégration votre abonnement : choisissez-le vous-même. |

*Configurer* sur la page de l'intégration change l'abonnement et ces valeurs :

| Option | Par défaut | Effet |
| --- | --- | --- |
| Nouveaux jeux des dernières semaines | 5 | Durée pendant laquelle un jeu est considéré comme nouveau ou retiré. |
| Vérifier toutes les | 6 h | Heures entre deux vérifications. |
| Tableau de bord dans la barre latérale | activé | Affiche le tableau de bord prêt à l'emploi. |

## Entités

| Entité | Affiche |
| --- | --- |
| *Jeux mensuels* | Les jeux mensuels à récupérer maintenant |
| *Date limite de récupération* | Le dernier jour pour les récupérer ; `estimated` est vrai si Sony ne l'a pas indiqué |
| *Nouveaux jeux* ¹ | Les jeux arrivés dans le catalogue de jeux ou celui des classiques ces dernières semaines |
| *Bientôt disponibles* | Les jeux annoncés qui ne sont pas encore là |
| *Prochaine arrivée* | Le jour des prochains jeux annoncés |
| *Jeux retirés* ¹ | Les jeux disparus des catalogues ces dernières semaines |
| *Taille du catalogue* ¹ | Les jeux des catalogues de votre abonnement |
| *Jeux suivis* | Les jeux de votre liste de suivi et leur situation |
| *Liste de suivi (liste de tâches)* | Ajoutez un titre, cochez-le ou supprimez-le |
| *Calendrier* | Arrivées et dates limites sous forme d'événements d'une journée |
| *Actualités (événement)* | Signale `monthly`, `added`, `announced`, `removed`, `deadline` ou `watchlist` |
| *Rappel de récupération : jours avant (nombre)* | Quand le rappel arrive ; 0 n'en envoie aucun |

¹ Seulement avec Extra ou Premium. Les listes sont dans l'attribut `games`, chaque jeu avec `title`, `image`,
`url`, `date`, `until`, `genres`, `platforms`, `rating`, etc. Elles ne vont pas dans la base de l'enregistreur.

La première vérification après la configuration ne fait qu'apprendre les listes ; les nouveautés viennent à partir
de la deuxième.

## Bon à savoir

- **Sony n'annonce pas les départs.** Les jeux des catalogues partent sans annonce que l'intégration pourrait lire : il n'y a donc pas de « bientôt retiré » pour eux. Ils apparaissent dans *Jeux retirés* dès qu'ils manquent dans le store lors de deux vérifications de suite.
- **Les dates peuvent varier selon le pays.** Les annonces viennent du PlayStation Blog qui, depuis juin 2026, donne ses dates pour les États-Unis, le Royaume-Uni et le Japon. La présence d'un jeu est toujours lue dans le store de votre pays.
- **Dates limites estimées.** Si le blog n'indique pas le dernier jour des jeux mensuels, l'intégration prend la veille du premier mardi du mois suivant et la marque comme estimation.
- **Le streaming demande Premium** et n'est pas proposé dans tous les pays.
- **Les interfaces ne sont pas documentées.** Sony peut les changer à tout moment. Les entités gardent alors leur dernier contenu et le journal indique l'erreur, jusqu'à une mise à jour de l'intégration.

## Notifications

Importez le blueprint avec le troisième bouton ci-dessus, ou sous *Paramètres → Automatisations et scènes →
Blueprints* avec cette adresse :

```
https://github.com/DarthSonic/ha-playstation-plus/blob/main/blueprints/automation/playstation_plus/playstation_plus_news.yaml
```

Créez-en une automatisation, choisissez les types de nouveautés et les destinataires, ainsi que la langue des
messages. *Exécuter* dans l'éditeur d'automatisations envoie un message de test.

Sans le blueprint, déclenchez vous-même sur l'entité événement. Son identifiant suit la langue qu'avait Home
Assistant lors de la configuration :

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

## Tableau de bord

*PlayStation Plus* apparaît dans la barre latérale dès que l'intégration est configurée. Un clic sur un jeu ouvre
ses détails : captures, description, note et le bouton *Suivre*.

Si *Timeout waiting for strategy element* s'affiche à la place, la page était déjà ouverte lors de la configuration,
ou elle a été chargée pendant le démarrage de Home Assistant. Rechargez-la une fois ; fermez et rouvrez l'application.

![Les détails d'un jeu : captures d'écran, le bouton de suivi, note, abonnement, catalogue, plateforme, éditeur, classification, prix et description](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/details.jpg)

![Sur un téléphone : la liste des jeux mensuels et des nouveaux jeux, et les détails d'un jeu sur tout l'écran](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/phone.jpg)

- **Nouveautés :** les jeux mensuels et ce qui a rejoint les catalogues.
- **Arrivées et départs :** les jeux annoncés, votre liste de suivi et les jeux retirés.
- **Ma PlayStation :** seulement avec l'[intégration PlayStation Network](https://www.home-assistant.io/integrations/playstation_network/) de Home Assistant : trophées, ce à quoi vous et vos amis jouez, et votre console. [Configurez-la](https://my.home-assistant.io/redirect/config_flow_start/?domain=playstation_network) et la vue apparaît après un rechargement de la page.
- **Recherche :** tous les jeux de votre abonnement avec texte et filtres.

![La vue Recherche : un champ de recherche, le tri, les filtres avec le nombre de jeux que chacun afficherait, et les jeux avec l'abonnement nécessaire](https://raw.githubusercontent.com/DarthSonic/ha-playstation-plus/main/docs/images/search.jpg)

Le pied de page contient deux petits liens pour soutenir le projet. Son *x* le masque pendant 30 jours.

Ce tableau de bord n'est pas modifiable. Pour en avoir un à vous, désactivez *Tableau de bord dans la barre
latérale* dans les options, puis choisissez *Paramètres → Tableaux de bord → Ajouter un tableau de bord →
PlayStation Plus* (sous *Tableaux de bord communautaires*). Il s'ajuste dans sa configuration brute. `layout: grid`
affiche des jaquettes au lieu de listes ;
`my_playstation`, `search` et `sponsor` sur `false` retirent une vue ou le pied de page :

```yaml
strategy:
  type: custom:playstation-plus
  layout: grid
  my_playstation: false
```

Les listes existent aussi comme carte pour n'importe quel tableau de bord :

```yaml
type: custom:playstation-plus-games
entity: sensor.playstation_plus_new_games
catalog: game_catalog
layout: grid
limit: 6
```

## Aide

Un bug ou une idée ? [Ouvrez une issue](https://github.com/DarthSonic/ha-playstation-plus/issues) et, pour un bug, joignez les
diagnostics (*Paramètres → Appareils et services → PlayStation Plus → ⋮ → Télécharger les
diagnostics*).

Si l'intégration vous est utile, vous pouvez soutenir son développement via
[GitHub Sponsors](https://github.com/sponsors/DarthSonic) ou, sans compte GitHub,
sur [Ko-fi](https://ko-fi.com/darthsonic).

<!-- ha-marketplace:exclude-start -->
## Développement

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\run_tests.ps1
```

Sous Linux, lancez `pytest`. `sideload.ps1` copie l'intégration par SSH sur un Home Assistant pour
un test avant une version. Ce README existe en plusieurs langues ; une modification va dans toutes,
et `tests/test_repo_consistency.py` échoue tant qu'il manque à l'une une section, un lien, une
image, un tableau ou un bloc de code des autres.

## Licence

[Apache License 2.0](LICENSE).
<!-- ha-marketplace:exclude-end -->

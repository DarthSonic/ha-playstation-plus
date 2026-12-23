"""Texts of calendar events and to-do items.

Home Assistant translates the names of entities, states and attributes. Events of a calendar and
items of a to-do list are plain text, so their words are kept here.
"""

from __future__ import annotations

from typing import Final

CALENDAR_TEXT: Final[dict[str, dict[str, str]]] = {
    "en": {
        "monthly": "PlayStation Plus monthly games: {titles}",
        "deadline": "Last day to claim: {titles}",
        "added": "New on PlayStation Plus: {title}",
        "coming": "Coming to PlayStation Plus: {title}",
        "removed": "Gone from PlayStation Plus: {title}",
        "estimated": "Estimated: Sony has not named the last day.",
        "genres": "Genres",
        "platforms": "Platforms",
        "store": "Store",
    },
    "de": {
        "monthly": "Monatsspiele von PlayStation Plus: {titles}",
        "deadline": "Letzter Tag zum Sichern: {titles}",
        "added": "Neu bei PlayStation Plus: {title}",
        "coming": "Kommt zu PlayStation Plus: {title}",
        "removed": "Nicht mehr bei PlayStation Plus: {title}",
        "estimated": "Geschätzt: Sony hat den letzten Tag nicht genannt.",
        "genres": "Genres",
        "platforms": "Plattformen",
        "store": "Store",
    },
    "fr": {
        "monthly": "Jeux mensuels PlayStation Plus : {titles}",
        "deadline": "Dernier jour pour récupérer : {titles}",
        "added": "Nouveau sur PlayStation Plus : {title}",
        "coming": "Arrive sur PlayStation Plus : {title}",
        "removed": "N’est plus sur PlayStation Plus : {title}",
        "estimated": "Estimation : Sony n’a pas indiqué le dernier jour.",
        "genres": "Genres",
        "platforms": "Plateformes",
        "store": "Store",
    },
    "es": {
        "monthly": "Juegos mensuales de PlayStation Plus: {titles}",
        "deadline": "Último día para conseguir: {titles}",
        "added": "Nuevo en PlayStation Plus: {title}",
        "coming": "Llega a PlayStation Plus: {title}",
        "removed": "Ya no está en PlayStation Plus: {title}",
        "estimated": "Estimación: Sony no ha indicado el último día.",
        "genres": "Géneros",
        "platforms": "Plataformas",
        "store": "Store",
    },
    "it": {
        "monthly": "Giochi mensili di PlayStation Plus: {titles}",
        "deadline": "Ultimo giorno per riscattare: {titles}",
        "added": "Novità su PlayStation Plus: {title}",
        "coming": "In arrivo su PlayStation Plus: {title}",
        "removed": "Non più su PlayStation Plus: {title}",
        "estimated": "Stima: Sony non ha indicato l’ultimo giorno.",
        "genres": "Generi",
        "platforms": "Piattaforme",
        "store": "Store",
    },
}

WATCH_TEXT: Final[dict[str, dict[str, str]]] = {
    "en": {
        "coming": "Coming to PlayStation Plus on {date}",
        "monthly": "Monthly game, claim it by {date}",
        "monthly_open": "Monthly game",
        "game_catalog": "In the Game Catalog",
        "classics": "In the Classics Catalog",
        "gone": "Not on PlayStation Plus",
        "price": "price {price}",
        "date": "%b %d, %Y",
    },
    "de": {
        "coming": "Kommt am {date} zu PlayStation Plus",
        "monthly": "Monatsspiel, bis {date} sichern",
        "monthly_open": "Monatsspiel",
        "game_catalog": "Im Spielekatalog",
        "classics": "Im Klassiker-Katalog",
        "gone": "Nicht bei PlayStation Plus",
        "price": "Preis {price}",
        "date": "%d.%m.%Y",
    },
    "fr": {
        "coming": "Arrive sur PlayStation Plus le {date}",
        "monthly": "Jeu mensuel, à récupérer avant le {date} inclus",
        "monthly_open": "Jeu mensuel",
        "game_catalog": "Dans le catalogue de jeux",
        "classics": "Dans le catalogue des classiques",
        "gone": "Pas sur PlayStation Plus",
        "price": "prix {price}",
        "date": "%d/%m/%Y",
    },
    "es": {
        "coming": "Llega a PlayStation Plus el {date}",
        "monthly": "Juego mensual, consíguelo hasta el {date}",
        "monthly_open": "Juego mensual",
        "game_catalog": "En el catálogo de juegos",
        "classics": "En el catálogo de clásicos",
        "gone": "No está en PlayStation Plus",
        "price": "precio {price}",
        "date": "%d/%m/%Y",
    },
    "it": {
        "coming": "Arriva su PlayStation Plus il {date}",
        "monthly": "Gioco mensile, da riscattare entro il {date}",
        "monthly_open": "Gioco mensile",
        "game_catalog": "Nel catalogo giochi",
        "classics": "Nel catalogo dei classici",
        "gone": "Non è su PlayStation Plus",
        "price": "prezzo {price}",
        "date": "%d/%m/%Y",
    },
}


def texts(table: dict[str, dict[str, str]], language: str | None) -> dict[str, str]:
    """The texts of a table in a language, English for others."""
    return table.get((language or "en").split("-")[0].lower(), table["en"])

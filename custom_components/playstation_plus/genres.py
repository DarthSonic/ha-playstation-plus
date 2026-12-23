"""Names of Sony's genre codes, which its feed writes the same in every country."""

from __future__ import annotations

from typing import Final

GENRES: Final[dict[str, dict[str, str]]] = {
    "en": {
        "action": "Action",
        "adventure": "Adventure",
        "arcade": "Arcade",
        "brain_training": "Brain training",
        "casual": "Casual",
        "educational": "Educational",
        "family": "Family",
        "fighting": "Fighting",
        "fitness": "Fitness",
        "horror": "Horror",
        "music/rhythm": "Music/Rhythm",
        "party": "Party",
        "puzzle": "Puzzle",
        "quiz": "Quiz",
        "racing": "Racing",
        "role_playing_games": "Role-playing",
        "shooter": "Shooter",
        "simulation": "Simulation",
        "simulator": "Simulator",
        "sports": "Sports",
        "strategy": "Strategy",
        "unique": "Unique",
    },
    "de": {
        "action": "Action",
        "adventure": "Abenteuer",
        "arcade": "Arcade",
        "brain_training": "Gehirntraining",
        "casual": "Gelegenheitsspiel",
        "educational": "Lernspiel",
        "family": "Familie",
        "fighting": "Kampfspiel",
        "fitness": "Fitness",
        "horror": "Horror",
        "music/rhythm": "Musik/Rhythmus",
        "party": "Party",
        "puzzle": "Rätsel",
        "quiz": "Quiz",
        "racing": "Rennspiel",
        "role_playing_games": "Rollenspiel",
        "shooter": "Shooter",
        "simulation": "Simulation",
        "simulator": "Simulator",
        "sports": "Sport",
        "strategy": "Strategie",
        "unique": "Einzigartig",
    },
    "fr": {
        "action": "Action",
        "adventure": "Aventure",
        "arcade": "Arcade",
        "brain_training": "Entraînement cérébral",
        "casual": "Occasionnel",
        "educational": "Éducatif",
        "family": "Famille",
        "fighting": "Combat",
        "fitness": "Fitness",
        "horror": "Horreur",
        "music/rhythm": "Musique/Rythme",
        "party": "Jeu de groupe",
        "puzzle": "Réflexion",
        "quiz": "Quiz",
        "racing": "Course",
        "role_playing_games": "Jeu de rôle",
        "shooter": "Tir",
        "simulation": "Simulation",
        "simulator": "Simulateur",
        "sports": "Sport",
        "strategy": "Stratégie",
        "unique": "Unique",
    },
    "es": {
        "action": "Acción",
        "adventure": "Aventura",
        "arcade": "Arcade",
        "brain_training": "Entrenamiento mental",
        "casual": "Casual",
        "educational": "Educativo",
        "family": "Familiar",
        "fighting": "Lucha",
        "fitness": "Fitness",
        "horror": "Terror",
        "music/rhythm": "Música/Ritmo",
        "party": "Fiesta",
        "puzzle": "Puzles",
        "quiz": "Preguntas",
        "racing": "Carreras",
        "role_playing_games": "Rol",
        "shooter": "Disparos",
        "simulation": "Simulación",
        "simulator": "Simulador",
        "sports": "Deportes",
        "strategy": "Estrategia",
        "unique": "Único",
    },
    "it": {
        "action": "Azione",
        "adventure": "Avventura",
        "arcade": "Arcade",
        "brain_training": "Allenamento mentale",
        "casual": "Casual",
        "educational": "Educativo",
        "family": "Famiglia",
        "fighting": "Picchiaduro",
        "fitness": "Fitness",
        "horror": "Horror",
        "music/rhythm": "Musica/Ritmo",
        "party": "Party",
        "puzzle": "Rompicapo",
        "quiz": "Quiz",
        "racing": "Corse",
        "role_playing_games": "Gioco di ruolo",
        "shooter": "Sparatutto",
        "simulation": "Simulazione",
        "simulator": "Simulatore",
        "sports": "Sport",
        "strategy": "Strategia",
        "unique": "Unico",
    },
}

# The names the store uses on its product pages, back to the codes of the feed.
_CODES: Final = {
    **{name.casefold(): code for names in GENRES.values() for code, name in names.items()},
    "role playing games": "role_playing_games",
    "role-playing games": "role_playing_games",
    "rollenspiele": "role_playing_games",
}


def genre_code(name: str) -> str:
    """The code of a genre name; a name that is not known stays as it is."""
    return _CODES.get(name.casefold(), name)


def genre_label(code: str, language: str) -> str:
    """The name of a genre in a language, English for others."""
    names = GENRES.get(language.split("-")[0].lower(), GENRES["en"])
    if code in names:
        return names[code]
    # A new code of the feed reads better than its key; a name of the store has capitals.
    return code.replace("_", " ").capitalize() if code.islower() else code

"""Constants of the PlayStation Plus integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "playstation_plus"

CONF_REGION: Final = "region"
CONF_TIER: Final = "tier"
CONF_WINDOW_WEEKS: Final = "window_weeks"
CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_DASHBOARD: Final = "dashboard"

# The plans, each with the games of the one before it.
TIER_ESSENTIAL: Final = "essential"
TIER_EXTRA: Final = "extra"
TIER_PREMIUM: Final = "premium"
TIERS: Final = (TIER_ESSENTIAL, TIER_EXTRA, TIER_PREMIUM)
DEFAULT_TIER: Final = TIER_PREMIUM

# Where a game is offered: the monthly games to claim, the Game Catalog and the classics.
CATALOG_MONTHLY: Final = "monthly"
CATALOG_GAMES: Final = "game_catalog"
CATALOG_CLASSICS: Final = "classics"
CATALOGS: Final = (CATALOG_MONTHLY, CATALOG_GAMES, CATALOG_CLASSICS)
# The smallest plan that has the games of each list.
CATALOG_TIER: Final = {
    CATALOG_MONTHLY: TIER_ESSENTIAL,
    CATALOG_GAMES: TIER_EXTRA,
    CATALOG_CLASSICS: TIER_PREMIUM,
}

# Weeks a game counts as new, or as removed. The Game Catalog changes once a month.
DEFAULT_WINDOW_WEEKS: Final = 5
MIN_WINDOW_WEEKS: Final = 1
MAX_WINDOW_WEEKS: Final = 12

# Hours between two updates; the options flow allows the range below.
DEFAULT_SCAN_INTERVAL: Final = 6
MIN_SCAN_INTERVAL: Final = 3
MAX_SCAN_INTERVAL: Final = 24

# What the news entity reports.
EVENT_MONTHLY: Final = "monthly"
EVENT_ADDED: Final = "added"
EVENT_ANNOUNCED: Final = "announced"
EVENT_REMOVED: Final = "removed"
# The last days to claim the monthly games.
EVENT_DEADLINE: Final = "deadline"
# A game on the watchlist: the "stage" of the event says what happened.
EVENT_WATCHLIST: Final = "watchlist"
EVENT_TYPES: Final = [
    EVENT_MONTHLY,
    EVENT_ADDED,
    EVENT_ANNOUNCED,
    EVENT_REMOVED,
    EVENT_DEADLINE,
    EVENT_WATCHLIST,
]
STAGE_ANNOUNCED: Final = "announced"
STAGE_ARRIVED: Final = "arrived"
STAGE_REMOVED: Final = "removed"

# Keys of entities other parts look up.
NEWS_KEY: Final = "news"
WATCHLIST_KEY: Final = "watchlist"

# Days before the claim deadline of the monthly games the reminder comes; 0 sends none.
DEFAULT_DEADLINE_DAYS: Final = 3
MAX_DEADLINE_DAYS: Final = 14

STRATEGY_URL: Final = "/playstation_plus_frontend"
STRATEGY_FILE: Final = "playstation-plus-strategy.js"
# The footer of the dashboard, a file of the template.
SUPPORT_FILE: Final = "support-footer.js"
STRATEGY_TYPE: Final = "custom:playstation-plus"
# The dashboard in the sidebar, at the address the dialog for a new one suggests, too.
DASHBOARD_PATH: Final = "playstation-plus"
DASHBOARD_TITLE: Final = "PlayStation Plus"
DASHBOARD_ICON: Final = "mdi:controller"
DEFAULT_DASHBOARD: Final = True

# The stores that have a PlayStation Plus catalog, by country with their languages (each
# asked on 2026-12-23). The config flow also takes any other one that answers.
REGIONS: Final = (
    "da-DK",
    "de-AT",
    "de-CH",
    "de-DE",
    "en-AE",
    "en-AU",
    "en-CA",
    "en-GB",
    "en-HK",
    "en-IE",
    "en-IN",
    "en-NZ",
    "en-SA",
    "en-SG",
    "en-US",
    "en-ZA",
    "es-AR",
    "es-CL",
    "es-CO",
    "es-ES",
    "es-MX",
    "es-PE",
    "fi-FI",
    "fr-BE",
    "fr-CA",
    "fr-CH",
    "fr-FR",
    "it-CH",
    "it-IT",
    "ja-JP",
    "ko-KR",
    "nl-BE",
    "nl-NL",
    "no-NO",
    "pl-PL",
    "pt-BR",
    "pt-PT",
    "sv-SE",
    "tr-TR",
    "zh-Hant-HK",
    "zh-Hant-TW",
)
ENGLISH_REGION: Final = "en-US"

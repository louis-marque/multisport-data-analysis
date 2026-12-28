"""Configurations de chargement des competitions.

Chaque dictionnaire de ce module decrit une competition, sa configuration de
matchs, ses regles de decoupage et ses phases attendues.

Notes
-----
split_keys : list[str]
    Cles de metadata utilisees pour separer un dataset en plusieurs tournois.
split_label_keys : list[str]
    Cles de metadata utilisees pour nommer lisiblement les tournois decoupes.
points_system : dict
    Points attribues aux victoires, nuls et defaites.
phase_rules : dict
    Regles de detection des phases de groupes et d'elimination.
default_unknown_phase : str
    Phase utilisee pour les matchs non reconnus : ``"group"`` ou
    ``"elimination"``.
"""

from loader.Mappings.mappings_match import (
    BADMINTON_MATCH_CONFIG,
    BASKETBALL_MATCH_CONFIG,
    CHESS_MATCH_CONFIG,
    FOOTBALL_EUROPEAN_LEAGUES_MATCH_CONFIG,
    LEAGUE_OF_LEGENDS_MATCH_CONFIG,
    STARCRAFT_2_MATCH_CONFIG,
    TENNIS_ATP_MATCH_CONFIG,
    TENNIS_WTA_MATCH_CONFIG,
    VOLLEYBALL_MEN_MATCH_CONFIG,
    VOLLEYBALL_WOMEN_MATCH_CONFIG,
    FOOTBALL_CHAMPIONS_LEAGUE_MATCH_CONFIG,
    COUNTER_STRIKE_2_MATCH_CONFIG,
)


BASKETBALL_COMPETITION_CONFIG = {
    "name": "Basketball Season",
    "sport": "Basketball",
    "competition_type": "basketball",
    "sexe": "H",
    "best_of": 1,
    "metadata": {},
    "match_config": BASKETBALL_MATCH_CONFIG,
    "split_keys": ["season"],
    "points_system": {"win": 1, "draw": 0, "loss": 0},
    "phase_rules": {
        "group_stage_values": ["regular_season"],
        "elimination_stage_values": ["playoffs"],
        "group_display": {"mode": "none"},
    },
}

FOOTBALL_EUROPEAN_LEAGUES_COMPETITION_CONFIG = {
    "name": "European Football League",
    "sport": "Football",
    "sexe": "H",
    "best_of": 1,
    "metadata": {},
    "match_config": FOOTBALL_EUROPEAN_LEAGUES_MATCH_CONFIG,
    "split_keys": ["league_id", "season"],
    "split_label_keys": ["league_name", "season"],
    "points_system": {"win": 3, "draw": 1, "loss": 0},
    "phase_rules": {
        "display_by_stage": True,
        "group_display": {"mode": "none"},
    },
}

LEAGUE_OF_LEGENDS_COMPETITION_CONFIG = {
    "name": "League of Legends Split",
    "sport": "League of Legends",
    "sexe": "M",
    "best_of": 1,
    "metadata": {},
    "match_config": LEAGUE_OF_LEGENDS_MATCH_CONFIG,
    "points_system": {"win": 1, "draw": 0, "loss": 0},
    "default_unknown_phase": "group",
}

VOLLEYBALL_MEN_COMPETITION_CONFIG = {
    "name": "Volleyball Men Tournament",
    "sport": "Volleyball",
    "sexe": "H",
    "best_of": 5,
    "metadata": {},
    "match_config": VOLLEYBALL_MEN_MATCH_CONFIG,
    "phase_rules": {
        "group_stage_contains": ["preliminary", "pool"],
        "elimination_stage_contains": ["quarterfinal", "semifinal", "bronze", "gold medal"],
        "group_display": {"mode": "metadata", "keys": ["pool", "group"], "prefix": "Groupe"},
    },
}

VOLLEYBALL_WOMEN_COMPETITION_CONFIG = {
    "name": "Volleyball Women Tournament",
    "sport": "Volleyball",
    "sexe": "F",
    "best_of": 5,
    "metadata": {},
    "match_config": VOLLEYBALL_WOMEN_MATCH_CONFIG,
    "phase_rules": {
        "group_stage_contains": ["preliminary", "pool"],
        "elimination_stage_contains": ["quarterfinal", "semifinal", "bronze", "gold medal"],
        "group_display": {"mode": "metadata", "keys": ["pool", "group"], "prefix": "Groupe"},
    },
}

FOOTBALL_CHAMPIONS_LEAGUE_COMPETITION_CONFIG = {
    "name": "UEFA Champions League",
    "sport": "Football",
    "sexe": "H",
    "best_of": 1,
    "metadata": {},
    "match_config": FOOTBALL_CHAMPIONS_LEAGUE_MATCH_CONFIG,
    "phase_rules": {
        "group_stage_values": ["group"],
        "elimination_stage_values": ["knockout"],
        "elimination_round_values": ["RO8", "RO4", "RO2"],
        "group_display": {"mode": "metadata", "keys": ["group"], "prefix": "Groupe"},
    },
}

COUNTER_STRIKE_2_COMPETITION_CONFIG = {
    "name": "Counter-Strike 2 Tournament",
    "sport": "Counter-Strike 2",
    "sexe": "M",
    "best_of": 1,
    "metadata": {},
    "match_config": COUNTER_STRIKE_2_MATCH_CONFIG,
    "phase_rules": {
        "group_stage_values": ["1", "2", "3"],
        "elimination_stage_values": ["PlayOffs"],
        "group_display": {"mode": "metadata", "keys": ["group"], "prefix": "Groupe"},
    },
}

CHESS_COMPETITION_CONFIG = {
    "name": "Chess Tournament",
    "sport": "Chess",
    "sexe": "M",
    "best_of": 1,
    "metadata": {},
    "match_config": CHESS_MATCH_CONFIG,
    "phase_rules": {
        "group_metadata_keys": ["section"],
        "group_stage_values": ["1", "2", "3", "4"],
        "elimination_stage_values": ["5", "6", "7", "8"],
        "display_section": True,
        "group_display": {"mode": "metadata", "keys": ["section"], "prefix": "Section"},
    },
    "default_unknown_phase": "elimination",
}

BADMINTON_COMPETITION_CONFIG = {
    "name": "Badminton Tournament",
    "sport": "Badminton",
    "sexe": "M",
    "best_of": 3,
    "metadata": {},
    "match_config": BADMINTON_MATCH_CONFIG,
    "split_keys": ["tournament"],
    "phase_rules": {
        "elimination_stage_contains": [
            "qualification",
            "round",
            "quarter",
            "semi",
            "final",
        ],
    },
    "default_unknown_phase": "elimination",
}

STARCRAFT_2_COMPETITION_CONFIG = {
    "name": "StarCraft 2 Tournament",
    "sport": "StarCraft 2",
    "sexe": "M",
    "best_of": 3,
    "metadata": {},
    "match_config": STARCRAFT_2_MATCH_CONFIG,
    "phase_rules": {
        "group_metadata_keys": ["group"],
        "group_stage_values": ["RO32", "RO16"],
        "elimination_round_values": ["RO8", "RO4", "RO2"],
        "display_round_group": True,
        "group_display": {
            "mode": "round_and_group",
            "group_key": "group",
            "group_prefix": "Groupe",
        },
    },
}

TENNIS_ATP_COMPETITION_CONFIG = {
    "name": "ATP 2024",
    "sport": "Tennis",
    "sexe": "H",
    "best_of": 3,
    "metadata": {"tour": "ATP"},
    "match_config": TENNIS_ATP_MATCH_CONFIG,
    "split_keys": ["tourney_id"],
    "split_label_keys": ["tourney_name"],
    "phase_rules": {
        "elimination_round_values": ["R128", "R64", "R32", "R16", "QF", "SF", "F"],
    },
    "default_unknown_phase": "elimination",
}

TENNIS_WTA_COMPETITION_CONFIG = {
    "name": "WTA 2024",
    "sport": "Tennis",
    "sexe": "F",
    "best_of": 3,
    "metadata": {"tour": "WTA"},
    "match_config": TENNIS_WTA_MATCH_CONFIG,
    "split_keys": ["tourney_id"],
    "split_label_keys": ["tourney_name"],
    "phase_rules": {
        "elimination_round_values": ["R128", "R64", "R32", "R16", "QF", "SF", "F"],
    },
    "default_unknown_phase": "elimination",
}

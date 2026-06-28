from __future__ import annotations

from datetime import datetime, timedelta
from app.config import TEAM_ALIAS, FASE_LABELS, STADIUM_BRT_OFFSETS

def normalize_team_name(name: str, valid_teams: list[str]) -> str | None:
    if name in valid_teams:
        return name
    alias = TEAM_ALIAS.get(name)
    if alias and alias in valid_teams:
        return alias
    lower = {t.lower(): t for t in valid_teams}
    return lower.get(name.lower())

def _parse_local_date(local_date: str) -> datetime | None:
    try:
        return datetime.strptime(local_date, "%m/%d/%Y %H:%M")
    except (ValueError, TypeError):
        return None

def format_api_match_data(game: dict, stadiums: dict[str, dict]) -> dict:
    stadium_id = str(game.get("stadium_id", ""))
    stadium_info = stadiums.get(stadium_id, {})
    stadium_name = stadium_info.get("name", f"Estádio {stadium_id}")
    stadium_country = stadium_info.get("country", "United States")
    phase_type = game.get("type", "group")
    fase = FASE_LABELS.get(phase_type, phase_type.upper())
    grupo = game.get("group", "?")
    dt = _parse_local_date(game.get("local_date", ""))
    local_date_str = game.get("local_date", "")
    if dt:
        offset = STADIUM_BRT_OFFSETS.get(stadium_id, 0)
        dt += timedelta(hours=offset)
        local_date_str = dt.strftime("%m/%d/%Y %H:%M")

    home_en = game.get("home_team_name_en") or game.get("home_team_label", "A definir")
    away_en = game.get("away_team_name_en") or game.get("away_team_label", "A definir")

    home_score = game.get("home_score")
    away_score = game.get("away_score")
    finished = str(game.get("finished", "FALSE")).upper() == "TRUE"

    score_display = None
    time_elapsed = str(game.get("time_elapsed", "notstarted")).lower()
    
    if time_elapsed != "notstarted" and home_score not in (None, "null") and away_score not in (None, "null"):
        score_display = f"{home_score} × {away_score}"

    return {
        "id": str(game.get("id", "")),
        "grupo": grupo,
        "fase": fase,
        "type": phase_type,
        "home": home_en,
        "away": away_en,
        "home_score": int(home_score) if home_score not in (None, "null") else None,
        "away_score": int(away_score) if away_score not in (None, "null") else None,
        "score_display": score_display,
        "finished": finished,
        "time_elapsed": game.get("time_elapsed", "notstarted"),
        "date": dt.strftime("%Y-%m-%d") if dt else "2026",
        "datetime": local_date_str,
        "stadium": stadium_name,
        "country": stadium_country,
        "matchday": game.get("matchday", ""),
    }

def find_match_by_id(jogos: list[dict], match_id: str) -> dict | None:
    for jogo in jogos:
        if str(jogo.get("id")) == str(match_id):
            return jogo
    return None

def extract_city_from_stadium(stadium_str: str) -> str:
    if ", " in stadium_str:
        return stadium_str.split(", ")[-1]
    return ""

"""Carregamento da base de dados."""

from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

import pandas as pd

from app.config import DATA_DIR, WORLD_CUP_TOURNAMENTS, WEEKDAY_PT, MONTH_PT


def _results_path() -> Path:
    path = DATA_DIR / "results.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Base não encontrada em {path}. Execute: python backend/scripts/download_data.py"
        )
    return path

def _goalscorers_path() -> Path:
    return DATA_DIR / "goalscorers.csv"

def _weather_path() -> Path:
    return DATA_DIR / "wc_historical_weather.csv"


def load_raw_results() -> pd.DataFrame:
    df = pd.read_csv(_results_path())
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df

def enrich_matches(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out = out.dropna(subset=["date", "home_team", "away_team", "home_score", "away_score"])
    out["home_score"] = out["home_score"].astype(int)
    out["away_score"] = out["away_score"].astype(int)

    out["weekday"] = out["date"].dt.day_name()
    out["weekday_pt"] = out["weekday"].map(WEEKDAY_PT)
    out["month"] = out["date"].dt.month
    out["month_pt"] = out["month"].map(MONTH_PT)
    out["year"] = out["date"].dt.year

    out["result"] = out.apply(_match_result, axis=1)
    out["total_goals"] = out["home_score"] + out["away_score"]
    out["home_win"] = (out["result"] == "home_win").astype(int)
    out["draw"] = (out["result"] == "draw").astype(int)
    out["away_win"] = (out["result"] == "away_win").astype(int)

    out["neutral"] = out.get("neutral", False)
    if out["neutral"].dtype == object:
        out["neutral"] = out["neutral"].astype(str).str.lower().isin(["true", "1", "yes"])

    try:
        weather_df = pd.read_csv(_weather_path())
        weather_df["date"] = pd.to_datetime(weather_df["date"])
        out = out.merge(
            weather_df[["date", "home_team", "away_team", "latitude", "longitude", "temp_mean", "temp_max"]],
            on=["date", "home_team", "away_team"],
            how="left"
        )
    except FileNotFoundError:
        out["latitude"] = 0.0
        out["longitude"] = 0.0
        out["temp_mean"] = 20.0
        out["temp_max"] = 20.0
        
    out["latitude"] = out["latitude"].fillna(0.0)
    out["longitude"] = out["longitude"].fillna(0.0)
    out["temp_mean"] = out["temp_mean"].fillna(20.0)
    out["temp_max"] = out["temp_max"].fillna(20.0)

    out["oeste_greenwich"] = (out["longitude"] < 0).astype(int)

    out["temp_proxima_19"] = ((out["temp_mean"] >= 15) & (out["temp_mean"] <= 23)).astype(int)

    return out.reset_index(drop=True)

def _match_result(row: pd.Series) -> str:
    if row["home_score"] > row["away_score"]:
        return "home_win"
    if row["home_score"] < row["away_score"]:
        return "away_win"
    return "draw"

def _shootouts_path() -> Path:
    return DATA_DIR / "shootouts.csv"

def list_teams(df: pd.DataFrame | None = None) -> list[str]:
    data = df if df is not None else get_historical_dataset()
    teams = set(data["home_team"]).union(set(data["away_team"]))
    return sorted(teams)


@lru_cache(maxsize=1)
def get_goalscorers_dataset() -> pd.DataFrame:
    try:
        goals = pd.read_csv(_goalscorers_path())
        goals["date"] = pd.to_datetime(goals["date"], errors="coerce")
        goals["minute_clean"] = pd.to_numeric(goals["minute"].astype(str).str.extract(r'(\d+)')[0], errors='coerce')
        return goals
    except Exception:
        return pd.DataFrame()

@lru_cache(maxsize=1)
def get_shootouts_dataset() -> pd.DataFrame:
    try:
        shootouts = pd.read_csv(_shootouts_path())
        shootouts["date"] = pd.to_datetime(shootouts["date"], errors="coerce")
        return shootouts
    except Exception:
        return pd.DataFrame()

@lru_cache(maxsize=1)
def get_historical_dataset() -> pd.DataFrame:
    raw = load_raw_results()
    df_enriched = enrich_matches(raw)
    return df_enriched

@lru_cache(maxsize=1)
def get_historical_weather() -> pd.DataFrame:
    try:
        return pd.read_csv(_weather_path())
    except FileNotFoundError:
        return pd.DataFrame()

@lru_cache(maxsize=1)
def get_active_players_dataset() -> pd.DataFrame:
    path = DATA_DIR / "active_players.csv"
    try:
        df = pd.read_csv(path)
        cols_to_numeric = [
            "goals", "assists", "cards_yellow", "cards_red", "games", 
            "fouled", "minutes", "goals_per_shot_on_target", "gk_save_pct", "gk_games", "shots_on_target"
        ]
        if "age" in df.columns:
            df["age"] = pd.to_numeric(df["age"].astype(str).str.extract(r'^(\d{2})')[0], errors="coerce").fillna(0)
            
        for col in cols_to_numeric:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        return df
    except FileNotFoundError:
        return pd.DataFrame()

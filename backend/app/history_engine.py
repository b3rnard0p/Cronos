"""Motor base de extração de features."""

from __future__ import annotations

from functools import lru_cache
import pandas as pd
from app.mining.loader import get_goalscorers_dataset, get_shootouts_dataset, get_historical_dataset

def compute_anomaly_flags(s: dict, prefix: str = "") -> dict:
    feat = {}
    games = s["matches"]
    
    def win_pct(wins, total): return wins / total if total > 0 else 0.0

    feat[f"{prefix}c01"] = 1 if s["streak_wins"] >= 3 else 0
    feat[f"{prefix}c02"] = 1 if s["streak_unbeaten"] >= 5 else 0
    feat[f"{prefix}c03"] = 1 if s["streak_losses"] >= 3 else 0
    feat[f"{prefix}c04"] = 1 if (games >= 5 and s["streak_wins"] == 0 and s["recent_results"][-5:].count("win") == 0) else 0
    feat[f"{prefix}c05"] = 1 if (games >= 5 and all(g > 0 for g in s["recent_scored"][-5:])) else 0
    feat[f"{prefix}c06"] = 1 if (games >= 3 and all(g == 0 for g in s["recent_conceded"][-3:])) else 0
    feat[f"{prefix}c07"] = 1 if (games >= 5 and all(g > 0 for g in s["recent_conceded"][-5:])) else 0
    feat[f"{prefix}c08"] = 1 if (s["recent_scored"] and s["recent_scored"][-1] >= 3) else 0
    feat[f"{prefix}c09"] = 1 if (s["recent_conceded"] and s["recent_conceded"][-1] >= 3) else 0
    feat[f"{prefix}c10"] = 1 if (games >= 5 and s["recent_results"][-5:].count("win") == 5) else 0

    feat[f"{prefix}c11"] = 1 if s["shootout_wins"] >= 2 else 0
    feat[f"{prefix}c12"] = 1 if s["shootout_losses"] >= 2 else 0
    feat[f"{prefix}c13"] = s["last_match_penalty_scored"]
    feat[f"{prefix}c14"] = s["last_match_penalty_conceded"]
    feat[f"{prefix}c15"] = s["last_match_shootout"]

    feat[f"{prefix}c22"] = 1 if (s["oeste_matches"] >= 3 and win_pct(s["oeste_wins"], s["oeste_matches"]) > 0.7) else 0
    feat[f"{prefix}c23"] = 1 if (s["leste_matches"] >= 3 and win_pct(s["leste_wins"], s["leste_matches"]) > 0.7) else 0
    feat[f"{prefix}c24"] = 1 if (s["temp19_matches"] >= 3 and win_pct(s["temp19_wins"], s["temp19_matches"]) > 0.7) else 0
    feat[f"{prefix}c25"] = 1 if (games - s["temp19_matches"] >= 3 and win_pct(s["wins"] - s["temp19_wins"], games - s["temp19_matches"]) > 0.7) else 0

    feat[f"{prefix}c26"] = 1 if (s["weekend_matches"] >= 3 and win_pct(s["weekend_wins"], s["weekend_matches"]) > 0.7) else 0
    feat[f"{prefix}c27"] = 1 if (s["weekday_matches"] >= 3 and win_pct(s["weekday_wins"], s["weekday_matches"]) > 0.7) else 0
    feat[f"{prefix}c28"] = 1 if (s["summer_matches"] >= 3 and win_pct(s["summer_wins"], s["summer_matches"]) > 0.7) else 0
    feat[f"{prefix}c29"] = 1 if (s["winter_matches"] >= 3 and win_pct(s["winter_wins"], s["winter_matches"]) > 0.7) else 0
    
    feat[f"{prefix}c31"] = s["last_match_fast_goal"]
    feat[f"{prefix}c32"] = s["last_match_conceded_fast"]
    feat[f"{prefix}c33"] = s["last_match_late_goal"]
    feat[f"{prefix}c34"] = s["last_match_conceded_late"]
    feat[f"{prefix}c35"] = s["last_match_own_goal_beneficiary"]
    feat[f"{prefix}c36"] = s["last_match_own_goal_victim"]
    
    tot_g = s["1st_half_goals"] + s["2nd_half_goals"]
    feat[f"{prefix}c37"] = 1 if (tot_g >= 5 and s["1st_half_goals"] / tot_g > 0.6) else 0
    feat[f"{prefix}c38"] = 1 if (tot_g >= 5 and s["2nd_half_goals"] / tot_g > 0.6) else 0
    
    feat[f"{prefix}c39"] = s["last_match_comeback"]
    feat[f"{prefix}c40"] = s["last_match_choked"]

    feat[f"{prefix}c41"] = 1 if (games >= 5 and s["goals_scored"] / games >= 2.0) else 0
    feat[f"{prefix}c42"] = 1 if (games >= 5 and s["goals_conceded"] / games <= 0.8) else 0
    feat[f"{prefix}c43"] = 1 if (games >= 5 and s["draws"] / games >= 0.3) else 0
    feat[f"{prefix}c44"] = 1 if (games >= 5 and win_pct(s["wins"], games) >= 0.6) else 0
    feat[f"{prefix}c45"] = 1 if (games >= 5 and win_pct(s["wins"], games) <= 0.3) else 0
    feat[f"{prefix}c46"] = 1 if games >= 100 else 0
    feat[f"{prefix}c47"] = 1 if games <= 5 else 0
    
    tot_g_match = s["goals_scored"] + s["goals_conceded"]
    feat[f"{prefix}c48"] = 1 if (games >= 5 and tot_g_match / games >= 3.0) else 0
    feat[f"{prefix}c49"] = 1 if (games >= 5 and tot_g_match / games <= 1.5) else 0
    feat[f"{prefix}c50"] = 1 if (s["scored_first_matches"] >= 5 and win_pct(s["scored_first_wins"], s["scored_first_matches"]) >= 0.8) else 0

    return feat


def _compute_form_features(data: pd.DataFrame, return_states: bool = False) -> pd.DataFrame | tuple[pd.DataFrame, dict]:
    """Calcula curiosidades matemáticas de forma incremental."""
    goalscorers = get_goalscorers_dataset()
    shootouts = get_shootouts_dataset()

    goals_dict = {}
    if not goalscorers.empty:
        for _, row in goalscorers.iterrows():
            if pd.isna(row["date"]): continue
            key = (row["date"].date(), row["home_team"], row["away_team"])
            if key not in goals_dict:
                goals_dict[key] = []
            goals_dict[key].append(row)
            
    shootouts_dict = {}
    if not shootouts.empty:
        for _, row in shootouts.iterrows():
            if pd.isna(row["date"]): continue
            key = (row["date"].date(), row["home_team"], row["away_team"])
            shootouts_dict[key] = row["winner"]

    team_stats: dict[str, dict] = {}
    h2h_history: dict[tuple[str, str], list[dict]] = {}
    elo_dict: dict[str, float] = {}

    def init_team():
        return {
            "matches": 0, "wins": 0, "draws": 0, "losses": 0,
            "goals_scored": 0, "goals_conceded": 0,
            "streak_wins": 0, "streak_losses": 0, "streak_unbeaten": 0,
            "recent_results": [], "recent_scored": [], "recent_conceded": [],
            "shootout_wins": 0, "shootout_losses": 0,
            "oeste_wins": 0, "oeste_matches": 0,
            "leste_wins": 0, "leste_matches": 0,
            "temp19_wins": 0, "temp19_matches": 0,
            "weekend_wins": 0, "weekend_matches": 0,
            "weekday_wins": 0, "weekday_matches": 0,
            "summer_wins": 0, "summer_matches": 0,
            "winter_wins": 0, "winter_matches": 0,
            "1st_half_goals": 0, "2nd_half_goals": 0,
            "scored_first_wins": 0, "scored_first_matches": 0,
            "last_match_fast_goal": 0, "last_match_conceded_fast": 0,
            "last_match_late_goal": 0, "last_match_conceded_late": 0,
            "last_match_own_goal_beneficiary": 0, "last_match_own_goal_victim": 0,
            "last_match_penalty_scored": 0, "last_match_penalty_conceded": 0,
            "last_match_shootout": 0, "last_match_comeback": 0, "last_match_choked": 0,
            "last_wc_city": "", "last_wc_country": "",
            "country_matches": {}, "country_wins": {},
            "city_matches": {}, "city_wins": {}
        }

    rows: list[dict] = []
    
    for _, row in data.iterrows():
        home = row["home_team"]
        away = row["away_team"]
        key_h2h = tuple(sorted((home, away)))
        
        if home not in team_stats: team_stats[home] = init_team()
        if away not in team_stats: team_stats[away] = init_team()
        
        h_s = team_stats[home]
        a_s = team_stats[away]
        h2h = h2h_history.get(key_h2h, [])

        feat = {}

        h_games = h_s["matches"]
        a_games = a_s["matches"]
        
        feat.update(compute_anomaly_flags(h_s, prefix="home_"))
        feat.update(compute_anomaly_flags(a_s, prefix="away_"))
        
        h_h2h_wins = sum(1 for m in h2h if m["winner"] == home)
        a_h2h_wins = sum(1 for m in h2h if m["winner"] == away)
        h2h_draws = sum(1 for m in h2h if m["winner"] == "draw")
        h2h_len = len(h2h)
        
        feat["home_c16"] = 1 if (h2h_len >= 2 and h_h2h_wins == h2h_len) else 0
        feat["away_c16"] = 1 if (h2h_len >= 2 and a_h2h_wins == h2h_len) else 0
        feat["home_c17"] = 1 if (h2h_len >= 2 and h_h2h_wins == 0) else 0
        feat["away_c17"] = 1 if (h2h_len >= 2 and a_h2h_wins == 0) else 0
        feat["home_c18"] = 1 if any((m["home_goals"] >= 3 and m["winner"] == home) for m in h2h) else 0
        feat["away_c18"] = 1 if any((m["away_goals"] >= 3 and m["winner"] == away) for m in h2h) else 0
        feat["home_c19"] = 1 if (h2h_len >= 2 and h2h_draws / h2h_len >= 0.5) else 0
        feat["away_c19"] = 1 if (h2h_len >= 2 and h2h_draws / h2h_len >= 0.5) else 0
        feat["home_c20"] = 1 if h2h_len == 0 else 0
        feat["away_c20"] = 1 if h2h_len == 0 else 0
        
        is_neutral = int(bool(row.get("neutral", False)))
        feat["home_c21"] = 1 if (not is_neutral) else 0
        feat["away_c21"] = 0
        
        feat["home_c30"] = 1 if (h_games == 0 or row["month"] != h_s.get("last_month", 0)) else 0
        feat["away_c30"] = 1 if (a_games == 0 or row["month"] != a_s.get("last_month", 0)) else 0


        feat["home_team"] = home
        feat["away_team"] = away
        feat["target"] = row["result"]

        if home not in elo_dict: elo_dict[home] = 1500.0
        if away not in elo_dict: elo_dict[away] = 1500.0
        
        home_elo = elo_dict[home]
        away_elo = elo_dict[away]
        
        feat["home_elo"] = home_elo
        feat["away_elo"] = away_elo

        rows.append(feat)

        res = row["result"]
        h_g = int(row["home_score"])
        a_g = int(row["away_score"])
        
        # Calculate Elo changes
        e_home = 1 / (1 + 10 ** ((away_elo - home_elo) / 400))
        e_away = 1 / (1 + 10 ** ((home_elo - away_elo) / 400))
        
        if res == "home_win":
            s_home, s_away = 1.0, 0.0
        elif res == "away_win":
            s_home, s_away = 0.0, 1.0
        else:
            s_home, s_away = 0.5, 0.5
            
        gd = abs(h_g - a_g)
        if gd <= 1:
            g_mult = 1.0
        elif gd == 2:
            g_mult = 1.5
        else:
            g_mult = (11.0 + gd) / 8.0
            
        k = 40.0
        if row.get("tournament") == "FIFA World Cup":
            k = 60.0
            
        elo_dict[home] = home_elo + k * g_mult * (s_home - e_home)
        elo_dict[away] = away_elo + k * g_mult * (s_away - e_away)
        
        h_s["matches"] += 1
        a_s["matches"] += 1
        h_s["goals_scored"] += h_g
        h_s["goals_conceded"] += a_g
        a_s["goals_scored"] += a_g
        a_s["goals_conceded"] += h_g
        h_s["recent_scored"].append(h_g)
        h_s["recent_conceded"].append(a_g)
        a_s["recent_scored"].append(a_g)
        a_s["recent_conceded"].append(h_g)
        h_s["last_month"] = row["month"]
        a_s["last_month"] = row["month"]

        if row.get("oeste_greenwich", 0):
            h_s["oeste_matches"] += 1
            a_s["oeste_matches"] += 1
            if res == "home_win": h_s["oeste_wins"] += 1
            if res == "away_win": a_s["oeste_wins"] += 1
        else:
            h_s["leste_matches"] += 1
            a_s["leste_matches"] += 1
            if res == "home_win": h_s["leste_wins"] += 1
            if res == "away_win": a_s["leste_wins"] += 1

        country = row.get("country", "")
        if country:
            h_s["country_matches"][country] = h_s["country_matches"].get(country, 0) + 1
            a_s["country_matches"][country] = a_s["country_matches"].get(country, 0) + 1
            if res == "home_win": h_s["country_wins"][country] = h_s["country_wins"].get(country, 0) + 1
            if res == "away_win": a_s["country_wins"][country] = a_s["country_wins"].get(country, 0) + 1

        city = row.get("city", "")
        if city:
            h_s["city_matches"][city] = h_s["city_matches"].get(city, 0) + 1
            a_s["city_matches"][city] = a_s["city_matches"].get(city, 0) + 1
            if res == "home_win": h_s["city_wins"][city] = h_s["city_wins"].get(city, 0) + 1
            if res == "away_win": a_s["city_wins"][city] = a_s["city_wins"].get(city, 0) + 1

        if row.get("temp_proxima_19", 0):
            h_s["temp19_matches"] += 1
            a_s["temp19_matches"] += 1
            if res == "home_win": h_s["temp19_wins"] += 1
            if res == "away_win": a_s["temp19_wins"] += 1

        wk = row["date"].weekday()
        if wk >= 5:
            h_s["weekend_matches"] += 1
            a_s["weekend_matches"] += 1
            if res == "home_win": h_s["weekend_wins"] += 1
            if res == "away_win": a_s["weekend_wins"] += 1
        else:
            h_s["weekday_matches"] += 1
            a_s["weekday_matches"] += 1
            if res == "home_win": h_s["weekday_wins"] += 1
            if res == "away_win": a_s["weekday_wins"] += 1

        m = row["month"]
        if m in [6, 7, 8]:
            h_s["summer_matches"] += 1
            a_s["summer_matches"] += 1
            if res == "home_win": h_s["summer_wins"] += 1
            if res == "away_win": a_s["summer_wins"] += 1
        elif m in [11, 12, 1, 2]:
            h_s["winter_matches"] += 1
            a_s["winter_matches"] += 1
            if res == "home_win": h_s["winter_wins"] += 1
            if res == "away_win": a_s["winter_wins"] += 1

        if res == "home_win":
            h_s["wins"] += 1; h_s["recent_results"].append("win")
            a_s["losses"] += 1; a_s["recent_results"].append("loss")
            h_s["streak_wins"] += 1; h_s["streak_losses"] = 0; h_s["streak_unbeaten"] += 1
            a_s["streak_wins"] = 0; a_s["streak_losses"] += 1; a_s["streak_unbeaten"] = 0
            winner = home
        elif res == "away_win":
            a_s["wins"] += 1; a_s["recent_results"].append("win")
            h_s["losses"] += 1; h_s["recent_results"].append("loss")
            a_s["streak_wins"] += 1; a_s["streak_losses"] = 0; a_s["streak_unbeaten"] += 1
            h_s["streak_wins"] = 0; h_s["streak_losses"] += 1; h_s["streak_unbeaten"] = 0
            winner = away
        else:
            h_s["draws"] += 1; h_s["recent_results"].append("draw")
            a_s["draws"] += 1; a_s["recent_results"].append("draw")
            h_s["streak_wins"] = 0; h_s["streak_losses"] = 0; h_s["streak_unbeaten"] += 1
            a_s["streak_wins"] = 0; a_s["streak_losses"] = 0; a_s["streak_unbeaten"] += 1
            winner = "draw"

        h2h_history.setdefault(key_h2h, []).append({
            "winner": winner, 
            "home_goals": h_g if home == key_h2h[0] else a_g,
            "away_goals": a_g if home == key_h2h[0] else h_g
        })

        key_match = (row["date"].date(), home, away)
        
        for s in [h_s, a_s]:
            s["last_match_fast_goal"] = 0
            s["last_match_conceded_fast"] = 0
            s["last_match_late_goal"] = 0
            s["last_match_conceded_late"] = 0
            s["last_match_own_goal_beneficiary"] = 0
            s["last_match_own_goal_victim"] = 0
            s["last_match_penalty_scored"] = 0
            s["last_match_penalty_conceded"] = 0
            s["last_match_comeback"] = 0
            s["last_match_choked"] = 0
            s["last_match_shootout"] = 0

        first_scorer_team = None
        
        if key_match in goals_dict:
            match_goals = sorted(goals_dict[key_match], key=lambda x: x["minute_clean"])
            if match_goals:
                first_scorer_team = match_goals[0]["team"]
                if first_scorer_team == home:
                    h_s["scored_first_matches"] += 1
                    if res == "home_win": h_s["scored_first_wins"] += 1
                    if res == "away_win":
                        h_s["last_match_choked"] = 1
                        a_s["last_match_comeback"] = 1
                elif first_scorer_team == away:
                    a_s["scored_first_matches"] += 1
                    if res == "away_win": a_s["scored_first_wins"] += 1
                    if res == "home_win":
                        a_s["last_match_choked"] = 1
                        h_s["last_match_comeback"] = 1

            for g in match_goals:
                tm = g["team"]
                op = away if tm == home else home
                if tm == home:
                    if g["minute_clean"] <= 45: h_s["1st_half_goals"] += 1
                    else: h_s["2nd_half_goals"] += 1
                else:
                    if g["minute_clean"] <= 45: a_s["1st_half_goals"] += 1
                    else: a_s["2nd_half_goals"] += 1
                    
                if g["minute_clean"] <= 15:
                    if tm == home: h_s["last_match_fast_goal"] = 1; a_s["last_match_conceded_fast"] = 1
                    else: a_s["last_match_fast_goal"] = 1; h_s["last_match_conceded_fast"] = 1
                if g["minute_clean"] >= 85:
                    if tm == home: h_s["last_match_late_goal"] = 1; a_s["last_match_conceded_late"] = 1
                    else: a_s["last_match_late_goal"] = 1; h_s["last_match_conceded_late"] = 1
                    
                if str(g["own_goal"]).lower() == "true":
                    if tm == home: a_s["last_match_own_goal_victim"] = 1; h_s["last_match_own_goal_beneficiary"] = 1
                    else: h_s["last_match_own_goal_victim"] = 1; a_s["last_match_own_goal_beneficiary"] = 1
                
                if str(g["penalty"]).lower() == "true":
                    if tm == home: h_s["last_match_penalty_scored"] = 1; a_s["last_match_penalty_conceded"] = 1
                    else: a_s["last_match_penalty_scored"] = 1; h_s["last_match_penalty_conceded"] = 1

        if key_match in shootouts_dict:
            winner = shootouts_dict[key_match]
            h_s["last_match_shootout"] = 1
            a_s["last_match_shootout"] = 1
            if winner == home:
                h_s["shootout_wins"] += 1
                a_s["shootout_losses"] += 1
            elif winner == away:
                a_s["shootout_wins"] += 1
                h_s["shootout_losses"] += 1

        if row.get("tournament") == "FIFA World Cup":
            if city:
                h_s["last_wc_city"] = city
                a_s["last_wc_city"] = city
            if country:
                h_s["last_wc_country"] = country
                a_s["last_wc_country"] = country

    if return_states:
        return pd.DataFrame(rows).fillna(0), team_stats
    return pd.DataFrame(rows).fillna(0)


def get_team_curiosity_state(team: str) -> tuple[dict, dict]:
    """Extrai as curiosidades ATUAIS da equipe de forma ultra rápida filtrando apenas seus jogos."""
    df = get_historical_dataset()
    team_df = df[(df["home_team"] == team) | (df["away_team"] == team)].sort_values("date").reset_index(drop=True)
    
    if team_df.empty:
        return {}, {}
        
    _, team_stats = _compute_form_features(team_df, return_states=True)
    
    if team not in team_stats:
        return {}, {}
        
    s = team_stats[team]
    feat = compute_anomaly_flags(s)
    
    return feat, s

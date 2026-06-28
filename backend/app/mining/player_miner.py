"""Extrator de curiosidades de jogadores ativos baseados nas Eliminatórias recentes."""
import pandas as pd
from app.config import CURIOSITY_MAP
from app.mining.loader import get_active_players_dataset

def get_active_player_curiosities(team: str) -> list[dict]:
    """Retorna lista de curiosidades (dicionários) para a equipe atual com base nos jogadores."""
    df = get_active_players_dataset()
    if df.empty:
        return []

    mask = (df["team"] == team) | (df["team_country"] == team)
    team_players = df[mask].copy()

    if team_players.empty:
        return []

    curiosidades = []

    # 1. O Indisciplinado (Cartões)
    if "cards_yellow" in team_players.columns and "cards_red" in team_players.columns:
        team_players["penalty_score"] = team_players["cards_yellow"] + (team_players["cards_red"] * 3)
        if team_players["penalty_score"].max() > 0:
            bad_boy = team_players.loc[team_players["penalty_score"].idxmax()]
            
            if bad_boy["cards_yellow"] >= 2 or bad_boy["cards_red"] >= 1:
                yellows = int(bad_boy["cards_yellow"])
                reds = int(bad_boy["cards_red"])
                
                red_text = f" e {reds} cartão(ões) vermelho(s)." if reds > 0 else "."
                texto = CURIOSITY_MAP["c51"].format(player=bad_boy['player'], yellows=yellows, red_text=red_text)
                    
                curiosidades.append({
                    "category": "context_players_cards",
                    "team": team,
                    "description": texto,
                    "weight": 1.4,
                    "sample_size": yellows + reds
                })

    # 2. A Estrela do Elenco (Gols + Assistências)
    if "goals" in team_players.columns and "assists" in team_players.columns:
        team_players["offensive_score"] = team_players["goals"] + team_players["assists"]
        if team_players["offensive_score"].max() > 0:
            star = team_players.loc[team_players["offensive_score"].idxmax()]
            
            if star["goals"] + star["assists"] >= 3:
                goals = int(star["goals"])
                assists = int(star["assists"])
                
                texto = CURIOSITY_MAP["c52"].format(player=star['player'], goals=goals, assists=assists)
                
                curiosidades.append({
                    "category": "context_players_star",
                    "team": team,
                    "description": texto,
                    "weight": 1.5,
                    "sample_size": goals + assists
                })

    # 3. O Caçado (Faltas Sofridas)
    if "fouled" in team_players.columns and "minutes" in team_players.columns:
        valid_players = team_players[team_players["minutes"] >= 180].copy()
        if not valid_players.empty and valid_players["fouled"].max() > 0:
            target = valid_players.loc[valid_players["fouled"].idxmax()]
            if target["fouled"] >= 5:
                fouled_count = int(target["fouled"])
                texto = CURIOSITY_MAP["c53"].format(player=target['player'], fouled_count=fouled_count)
                curiosidades.append({
                    "category": "context_players_fouled",
                    "team": team,
                    "description": texto,
                    "weight": 1.2,
                    "sample_size": fouled_count
                })

    # 4. O Sniper (Eficiência de Chutes)
    if "goals_per_shot_on_target" in team_players.columns and "goals" in team_players.columns and "shots_on_target" in team_players.columns:
        valid_snipers = team_players[team_players["goals"] >= 2].copy()
        if not valid_snipers.empty:
            sniper = valid_snipers.loc[valid_snipers["goals_per_shot_on_target"].idxmax()]
            rate = sniper["goals_per_shot_on_target"]
            if rate >= 0.5:
                shots_needed = round(1 / rate, 1) if rate > 0 else 0
                texto = CURIOSITY_MAP["c54"].format(player=sniper['player'], shots_needed=shots_needed)
                curiosidades.append({
                    "category": "context_players_sniper",
                    "team": team,
                    "description": texto,
                    "weight": 1.3,
                    "sample_size": int(sniper["goals"])
                })

    # 5. O Paredão (Goleiros)
    if "gk_save_pct" in team_players.columns and "gk_games" in team_players.columns:
        valid_gks = team_players[team_players["gk_games"] >= 2].copy()
        if not valid_gks.empty and valid_gks["gk_save_pct"].max() > 0:
            wall = valid_gks.loc[valid_gks["gk_save_pct"].idxmax()]
            if wall["gk_save_pct"] >= 75.0:
                pct = wall["gk_save_pct"]
                texto = CURIOSITY_MAP["c56"].format(player=wall['player'], pct=pct)
                curiosidades.append({
                    "category": "context_players_wall",
                    "team": team,
                    "description": texto,
                    "weight": 1.4,
                    "sample_size": int(wall["gk_games"])
                })

    # 6. Idade Real do Time (Ponderada por Minutos)
    if "age" in team_players.columns and "minutes" in team_players.columns:
        total_minutes = team_players["minutes"].sum()
        if total_minutes > 0:
            weighted_age = (team_players["age"] * team_players["minutes"]).sum() / total_minutes
            if weighted_age >= 29:
                texto = CURIOSITY_MAP["c57"].format(weighted_age=weighted_age)
                curiosidades.append({
                    "category": "context_players_age",
                    "team": team,
                    "description": texto,
                    "weight": 1.1,
                    "sample_size": int(total_minutes / 90)
                })
            elif weighted_age <= 24:
                texto = CURIOSITY_MAP["c58"].format(weighted_age=weighted_age)
                curiosidades.append({
                    "category": "context_players_age",
                    "team": team,
                    "description": texto,
                    "weight": 1.0,
                    "sample_size": int(total_minutes / 90)
                })

    return curiosidades

def get_goal_timing_curiosities(team: str) -> list[dict]:
    """Extrai curiosidades sobre a minutagem histórica de gols."""
    from app.mining.loader import get_goalscorers_dataset, get_historical_dataset
    
    hist_df = get_historical_dataset()
    team_hist = hist_df[(hist_df["home_team"] == team) | (hist_df["away_team"] == team)]
    hist_keys = set(zip(team_hist["date"].dt.date, team_hist["home_team"], team_hist["away_team"]))
    
    goals = get_goalscorers_dataset()
    if goals.empty:
        return []
        
    team_goals = goals[goals["team"] == team].copy()
    if team_goals.empty:
        return []
        
    valid_goals = []
    for _, row in team_goals.iterrows():
        key = (pd.to_datetime(row["date"]).date(), row["home_team"], row["away_team"])
        if key in hist_keys and pd.notna(row["minute_clean"]):
            valid_goals.append(row["minute_clean"])
            
    if len(valid_goals) < 5:
        return []
        
    s = pd.Series(valid_goals)
    
    curiosidades = []
    total_goals = len(s)
    
    # Pressão Inicial (0 a 20 min)
    early = s[s <= 20].count()
    if early / total_goals >= 0.25:
        pct_early = (early / total_goals) * 100
        texto = CURIOSITY_MAP["c59"].format(pct=pct_early)
        curiosidades.append({
            "category": "context_timing",
            "team": team,
            "description": texto,
            "weight": 1.4,
            "sample_size": total_goals
        })
        
    # Relógio Fatal (75 a 90+ min)
    late = s[s >= 75].count()
    if late / total_goals >= 0.30:
        pct_late = (late / total_goals) * 100
        texto = CURIOSITY_MAP["c60"].format(pct=pct_late)
        curiosidades.append({
            "category": "context_timing",
            "team": team,
            "description": texto,
            "weight": 1.4,
            "sample_size": total_goals
        })
        
    return curiosidades

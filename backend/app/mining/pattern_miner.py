"""Mineração de padrões e curiosidades baseados no dataset."""

import pandas as pd
from app.mining.loader import get_historical_dataset
from app.config import CURIOSITY_MAP
from app.mining.player_miner import get_goal_timing_curiosities
from app.history_engine import get_team_curiosity_state
from app.mining.player_miner import get_active_player_curiosities
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from functools import lru_cache

@lru_cache(maxsize=200)
def _get_city_coords(city: str, country: str) -> tuple[float, float]:
    try:
        from app.mining.loader import get_historical_weather
        weather_df = get_historical_weather()
        if not weather_df.empty:
            matches = weather_df[weather_df['city'].str.lower() == city.lower()]
            if not matches.empty:
                return float(matches.iloc[0]['latitude']), float(matches.iloc[0]['longitude'])
        
        geolocator = Nominatim(user_agent="cronos_miner", timeout=5)
        loc = geolocator.geocode(f"{city}, {country}")
        if loc:
            return loc.latitude, loc.longitude
    except:
        pass
    return 0.0, 0.0

def _get_contextual_curiosities(team: str, s: dict, match_city: str, match_country: str, match_lat: float, match_lon: float, match_temp: float) -> list:
    curiosities = []
    
    last_city = s.get("last_wc_city", "")
    last_country = s.get("last_wc_country", "")
    if last_city and match_lat != 0.0 and match_lon != 0.0:
        last_lat, last_lon = _get_city_coords(last_city, last_country)
        if last_lat != 0.0 and last_lon != 0.0:
            dist_km = geodesic((match_lat, match_lon), (last_lat, last_lon)).km
            if dist_km > 1000:
                curiosities.append({
                    "category": "context_geography",
                    "team": team,
                    "description": CURIOSITY_MAP["c55"].format(distance=int(dist_km), last_city=last_city),
                    "weight": 1.5,
                    "sample_size": 1
                })
    
    if match_city and match_city in s.get("city_matches", {}):
        matches = s["city_matches"][match_city]
        wins = s.get("city_wins", {}).get(match_city, 0)
        pct = (wins / matches) * 100
        curiosities.append({
            "category": "context_geography",
            "team": team,
            "description": f"Histórico na Cidade: A seleção já atuou {matches} vezes em {match_city} na história, com aproveitamento de vitórias de {pct:.0f}%.",
            "weight": 1.5,
            "sample_size": matches
        })
        
    if match_country and match_country in s.get("country_matches", {}):
        matches = s["country_matches"][match_country]
        wins = s.get("country_wins", {}).get(match_country, 0)
        pct = (wins / matches) * 100
        curiosities.append({
            "category": "context_geography",
            "team": team,
            "description": f"Histórico no País: A seleção já disputou {matches} jogos em {match_country}, alcançando um aproveitamento de vitórias de {pct:.0f}%.",
            "weight": 1.2,
            "sample_size": matches
        })
        
    if match_lon < 0 and s.get("oeste_matches", 0) > 0:
        matches = s["oeste_matches"]
        wins = s["oeste_wins"]
        pct = (wins / matches) * 100
        curiosities.append({
            "category": "context_geography",
            "team": team,
            "description": f"Histórico no Ocidente: A seleção já jogou {matches} vezes deste lado do globo, com aproveitamento de vitórias de {pct:.0f}%.",
            "weight": 1.0,
            "sample_size": matches
        })        
    elif match_lon >= 0 and s.get("leste_matches", 0) > 0:
        matches = s["leste_matches"]
        wins = s["leste_wins"]
        pct = (wins / matches) * 100
        curiosities.append({
            "category": "context_geography",
            "team": team,
            "description": f"Histórico no Oriente: A seleção já jogou {matches} vezes deste lado do globo, com aproveitamento de vitórias de {pct:.0f}%.",
            "weight": 1.0,
            "sample_size": matches
        })
        
    if 15 <= match_temp <= 23 and s.get("temp19_matches", 0) > 0:
        matches = s["temp19_matches"]
        wins = s["temp19_wins"]
        pct = (wins / matches) * 100
        curiosities.append({
            "category": "context_climate",
            "team": team,
            "description": f"Clima Agradável ({match_temp:.1f}°C): A equipe jogou {matches} vezes sob temperatura amena (15-23°C), vencendo {pct:.0f}% das partidas.",
            "weight": 1.0,
            "sample_size": matches
        })
    else:
        extremo_matches = s.get("matches", 0) - s.get("temp19_matches", 0)
        extremo_wins = s.get("wins", 0) - s.get("temp19_wins", 0)
        if extremo_matches > 0:
            pct = (extremo_wins / extremo_matches) * 100
            tipo = "frio intenso" if match_temp < 15 else "calor intenso"
            curiosities.append({
                "category": "context_climate",
                "team": team,
                "description": f"Clima Extremo ({match_temp:.1f}°C): A previsão indica {tipo}. Em {extremo_matches} jogos sob clima extremo na história, a seleção venceu {pct:.0f}%.",
                "weight": 1.0,
                "sample_size": extremo_matches
            })
            
    return curiosities

def mine_team_insights(team: str, is_home: bool = True, match_lat: float = 0.0, match_lon: float = 0.0, match_temp: float = 20.0, match_country: str = "United States", match_city: str = "New York") -> list[dict]:
    """
    Extrai as curiosidades históricas do time baseadas no seu estado exato após o último jogo oficial,
    e contextualiza com as informações reais da próxima partida (clima e geografia).
    """
    
    team_state_features, s = get_team_curiosity_state(team)
    
    if not team_state_features:
        return []
        
    total_matches = s.get("matches", 0)

    contextual_curiosities = []
    
    player_curiosities = get_active_player_curiosities(team)
    contextual_curiosities.extend(player_curiosities)
    
    timing_curiosities = get_goal_timing_curiosities(team)
    contextual_curiosities.extend(timing_curiosities)
    
    other_curiosities = []
    
    rel_curiosities = _get_contextual_curiosities(team, s, match_city, match_country, match_lat, match_lon, match_temp)
    contextual_curiosities.extend(rel_curiosities)
            
    for col in CURIOSITY_MAP.keys():
        if col in ["c22", "c23", "c24", "c25", "c51", "c52", "c53", "c54", "c55", "c56", "c57", "c58", "c59", "c60"]:
            continue
            
        val = team_state_features.get(col, 0)
            
        if val == 1:
            desc = CURIOSITY_MAP[col]
            other_curiosities.append({
                "category": "ml_feature_taboo",
                "team": team,
                "description": desc,
                "weight": 1.0,
                "sample_size": total_matches
            })

    import random
    random.seed(42)
    random.shuffle(other_curiosities)
    
    final_list = contextual_curiosities + other_curiosities
    return final_list
"""Orquestrador, pega os dados reais, curiosidades e resultado preditivo e devolve tudo junto."""

import concurrent.futures
from datetime import datetime
from app.prediction.model import execute_model_inference
from app.mining.pattern_miner import mine_team_insights

import httpx
from geopy.geocoders import Nominatim

from app.mining.loader import get_historical_weather

def _fetch_realtime_context(city: str, country: str, match_date: datetime):
    match_lat = 0.0
    match_lon = 0.0
    match_temp = 20.0
    
    if not city:
        return match_lat, match_lon, match_temp

    try:
        city_lower = city.lower()
        if "(" in city_lower:
            city_lower = city_lower.split("(")[0].strip()
            
        lat, lon = None, None

        weather_df = get_historical_weather()
        if not weather_df.empty:
            city_matches = weather_df[weather_df['city'].str.lower() == city_lower]
            if not city_matches.empty:
                lat = float(city_matches.iloc[0]['latitude'])
                lon = float(city_matches.iloc[0]['longitude'])
        
        if lat is None or lon is None:
            geolocator = Nominatim(user_agent="cronos_realtime", timeout=10)
            query = f"{city_lower}, {country}"
            location = geolocator.geocode(query)
            if location:
                lat = location.latitude
                lon = location.longitude
            else:
                lat, lon = 0.0, 0.0
                
        match_lat = lat
        match_lon = lon
        
        if lat != 0.0 and lon != 0.0:
            date_str = match_date.strftime("%Y-%m-%d")
            is_future = match_date > datetime.now()
            
            if is_future:
                url = "https://api.open-meteo.com/v1/forecast"
                params = {
                    "latitude": lat,
                    "longitude": match_lon,
                    "daily": "temperature_2m_mean",
                    "timezone": "auto"
                }
            else:
                url = "https://archive-api.open-meteo.com/v1/archive"
                params = {
                    "latitude": lat,
                    "longitude": match_lon,
                    "start_date": date_str,
                    "end_date": date_str,
                    "daily": "temperature_2m_mean",
                    "timezone": "auto"
                }
                
            resp = httpx.get(url, params=params, timeout=5.0)
            if resp.status_code == 200:
                data = resp.json()
                daily = data.get("daily", {})
                means = daily.get("temperature_2m_mean", [None])
                if means and means[0] is not None:
                    match_temp = means[0]
                    
    except Exception as e:
        print(f"Erro ao buscar clima para {city}: {e}")
        
    return match_lat, match_lon, match_temp

def orchestrate_match_analysis(home_team: str, away_team: str, match_date: datetime = None, neutral: bool = True, country: str = "United States", city: str = None, **kwargs) -> dict:
    """Prediz a partida usando o modelo ML e adiciona curiosidades reais e contextualizadas."""
    if match_date is None:
        match_date = datetime.now()
    month = match_date.month
    weekday_num = match_date.weekday()

    match_lat, match_lon, match_temp = _fetch_realtime_context(city, country, match_date)
    
    result = execute_model_inference(
        home_team=home_team, 
        away_team=away_team, 
        month=month, 
        weekday_num=weekday_num,
        match_lon=match_lon,
        match_temp=match_temp,
        is_neutral=neutral
    )
    
    result["home_team"] = home_team
    result["away_team"] = away_team
    
    predicted = result.get("predicted", "")
    label_map = {
        "home_win": f"Vitória de {home_team}",
        "away_win": f"Vitória de {away_team}",
        "draw": "Empate"
    }
    result["predicted_label"] = label_map.get(predicted, predicted)
    
    probs = result.get("probabilities", {})
    if predicted == "home_win":
        result["explanation"] = f"A predição indica vitória para {home_team}."
    elif predicted == "away_win":
        result["explanation"] = f"A predição indica vitória para {away_team}."
    else:
        result["explanation"] = "A predição indica empate."
    
    result["context"] = {
        "city": city,
        "country": country,
        "forecast_temperature": match_temp,
        "longitude": match_lon
    }
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_home = executor.submit(mine_team_insights, home_team, is_home=True, match_lat=match_lat, match_lon=match_lon, match_temp=match_temp, match_country=country, match_city=city)
        future_away = executor.submit(mine_team_insights, away_team, is_home=False, match_lat=match_lat, match_lon=match_lon, match_temp=match_temp, match_country=country, match_city=city)
        
        result["curiosities"] = {
            "home": future_home.result(),
            "away": future_away.result()
        }
    
    return result

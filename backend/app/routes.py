"""Rotas da API Cronos."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime

import httpx
from fastapi import APIRouter, HTTPException, Query

from app.mining.loader import list_teams
from app.explorer import exploratory_analysis, dataset_summary, get_model_report
from app.prediction.model import get_trained_model
from app.engine import orchestrate_match_analysis
from app.utils import normalize_team_name, _parse_local_date, format_api_match_data, find_match_by_id, extract_city_from_stadium

logger = logging.getLogger(__name__)

router = APIRouter()

WC26_BASE = "https://worldcup26.ir"
WC26_GAMES = f"{WC26_BASE}/get/games"
WC26_TEAMS = f"{WC26_BASE}/get/teams"
WC26_STADIUMS = f"{WC26_BASE}/get/stadiums"
WC26_GROUPS = f"{WC26_BASE}/get/groups"

TIMEOUT = 10.0

async def _fetch(url: str) -> dict:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPError as exc:
            logger.error("Erro ao buscar %s: %s", url, exc)
            raise HTTPException(503, f"API externa indisponível: {exc}") from exc


@router.get("/dataset/summary")
def api_dataset_summary():
    return dataset_summary()


@router.get("/eda")
def api_eda():
    return exploratory_analysis()


@router.get("/model")
def api_model():
    get_trained_model()
    return get_model_report()


@router.get("/copa2026/jogos", tags=["Copa 2026"])
async def api_copa2026_jogos():
    valid_teams = list_teams()
    games_data, stadiums_data = await asyncio.gather(
        _fetch(WC26_GAMES),
        _fetch(WC26_STADIUMS),
    )

    stadiums: dict[str, dict] = {}
    for s in stadiums_data.get("stadiums", []):
        sid = str(s.get("id", s.get("_id", "")))
        name = s.get("name_en") or s.get("name") or f"Estádio {sid}"
        city = s.get("city_en") or s.get("city", "")
        country = s.get("country_en") or s.get("country", "United States")
        stadiums[sid] = {
            "name": f"{name}{', ' + city if city else ''}",
            "country": country
        }

    raw_games = games_data.get("games", [])
    jogos = []
    for g in raw_games:
        match = format_api_match_data(g, stadiums)
        home_ok = bool(match["home"] and normalize_team_name(match["home"], valid_teams))
        away_ok = bool(match["away"] and normalize_team_name(match["away"], valid_teams))
        match["disponivel"] = home_ok and away_ok and match["home"] != "A definir" and match["away"] != "A definir"
        jogos.append(match)

    jogos.sort(key=lambda j: (j["date"], str(j["matchday"])))
    grupos = sorted(set(j["grupo"] for j in jogos))

    return {
        "fonte": "worldcup26.ir — ao vivo",
        "total": len(jogos),
        "jogos": jogos,
        "grupos": grupos,
    }

@router.get("/copa2026/news", tags=["Copa 2026"])
async def api_copa2026_news():
    """Busca notícias atualizadas de futebol via RSS feeds públicos do Brasil."""
    rss_urls = [
        "https://www.gazetaesportiva.com/futebol/feed/",
        "https://placar.com.br/feed/"
    ]
    
    try:
        tasks = [_fetch(f"https://api.rss2json.com/v1/api.json?rss_url={url}") for url in rss_urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        news = []
        for data in results:
            if isinstance(data, dict) and data.get("status") == "ok":
                items = data.get("items", [])
                for item in items:
                    thumbnail = item.get("thumbnail", "")
                    if not thumbnail and item.get("enclosure", {}).get("link"):
                        thumbnail = item.get("enclosure", {}).get("link")
                        
                    news.append({
                        "title": item.get("title", ""),
                        "link": item.get("link", ""),
                        "pubDate": item.get("pubDate", ""),
                        "description": item.get("description", ""),
                        "thumbnail": thumbnail,
                    })
        
        # Sort by pubDate descending
        news.sort(key=lambda x: x["pubDate"], reverse=True)
            
        return {"news": news}
    except Exception as e:
        logger.error(f"Erro ao buscar noticias: {e}")
        return {"news": []}

@router.get("/copa2026/tabela", tags=["Copa 2026"])
async def api_copa2026_tabela():
    groups_data, teams_data = await asyncio.gather(
        _fetch(WC26_GROUPS),
        _fetch(WC26_TEAMS),
    )
    
    teams_map: dict[str, str] = {}
    for t in teams_data.get("teams", []):
        tid = str(t.get("id", t.get("_id", "")))
        teams_map[tid] = t.get("name_en") or t.get("name") or f"Team {tid}"

    tabela = []
    for g in groups_data.get("groups", []):
        nome_grupo = g.get("name", "?")
        equipes = []
        for t in g.get("teams", []):
            tid = str(t.get("team_id"))
            equipes.append({
                "team": teams_map.get(tid, tid),
                "mp": int(t.get("mp", 0)),
                "w": int(t.get("w", 0)),
                "d": int(t.get("d", 0)),
                "l": int(t.get("l", 0)),
                "pts": int(t.get("pts", 0)),
                "gf": int(t.get("gf", 0)),
                "ga": int(t.get("ga", 0)),
                "gd": int(t.get("gd", 0)),
            })
        tabela.append({
            "grupo": nome_grupo,
            "equipes": equipes
        })

    tabela.sort(key=lambda x: x["grupo"])
    return {"tabela": tabela}

@router.get("/copa2026/analise/{jogo_id}", tags=["Copa 2026"])
async def api_copa2026_analise(jogo_id: str):
    data = await api_copa2026_jogos()
    
    jogo = find_match_by_id(data["jogos"], jogo_id)
    if not jogo:
        raise HTTPException(404, f"Jogo '{jogo_id}' não encontrado na API.")

    home_name = jogo["home"]
    away_name = jogo["away"]

    if home_name == "A definir" or away_name == "A definir":
        raise HTTPException(422, "Este jogo ainda não tem as seleções definidas (fase eliminatória futura).")

    valid_teams = list_teams()
    home = normalize_team_name(home_name, valid_teams)
    away = normalize_team_name(away_name, valid_teams)

    if not home:
        raise HTTPException(422, f"Seleção '{home_name}' não está na base histórica do Cronos.")
    if not away:
        raise HTTPException(422, f"Seleção '{away_name}' não está na base histórica do Cronos.")
    if home == away:
        raise HTTPException(400, "As seleções devem ser diferentes.")

    match_date_str = jogo.get("datetime", "")
    match_date = _parse_local_date(match_date_str) or datetime(2026, 6, 15)
    
    city_name = extract_city_from_stadium(jogo.get("stadium", ""))
        
    try:
        cronos = orchestrate_match_analysis(
            home_team=home,
            away_team=away,
            match_date=match_date,
            neutral=True,
            country=jogo.get("country", "United States"),
            city=city_name
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc

    curiosidades_home = cronos.get("curiosities", {}).get("home", [])
    curiosidades_away = cronos.get("curiosities", {}).get("away", [])

    return {
        "jogo": jogo,
        "cronos": cronos,
        "curiosidades": {
            "home": curiosidades_home,
            "away": curiosidades_away,
        },
        "comparison_note": (
            "O Cronos pondera fatos contextuais (tabus, clima, dia da semana, confronto direto) "
            "em tempo real para prever o resultado estatisticamente mais provável."
        ),
    }

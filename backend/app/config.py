from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
MODELS_DIR = ROOT_DIR / "models"
ARTIFACTS_DIR = ROOT_DIR / "artifacts"

WORLD_CUP_TOURNAMENTS = ("FIFA World Cup",)

MIN_PATTERN_SAMPLES = 2
MIN_WIN_RATE = 0.50
MIN_UNBEATEN_RATE = 0.50

FASE_LABELS: dict[str, str] = {
    "group": "Fase de Grupos",
    "r32": "16 avos",
    "r16": "Oitavas de Final",
    "qf": "Quartas de Final",
    "sf": "Semifinal",
    "final": "Final",
    "third": "Disputa de 3º lugar",
}

TEAM_ALIAS: dict[str, str] = {
    "United States":              "United States",
    "South Korea":                "South Korea",
    "South Africa":               "South Africa",
    "Czech Republic":             "Czech Republic",
    "Bosnia and Herzegovina":     "Bosnia and Herzegovina",
    "Democratic Republic of the Congo": "DR Congo",
    "Ivory Coast":                "Ivory Coast",
    "IR Iran":                    "Iran",
    "Iran":                       "Iran",
    "New Zealand":                "New Zealand",
    "Saudi Arabia":               "Saudi Arabia",
    "Cape Verde":                 "Cape Verde",
    "Costa Rica":                 "Costa Rica",
}

STADIUM_BRT_OFFSETS = {
    "1": 3, "2": 3, "3": 3,
    "4": 2, "5": 2, "6": 2,
    "7": 1, "8": 1, "9": 1, "10": 1, "11": 1, "12": 1,
    "13": 4, "14": 4, "15": 4, "16": 4
}

WEEKDAY_PT = {
    "Monday": "segunda-feira",
    "Tuesday": "terça-feira",
    "Wednesday": "quarta-feira",
    "Thursday": "quinta-feira",
    "Friday": "sexta-feira",
    "Saturday": "sábado",
    "Sunday": "domingo",
}

MONTH_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}

CURIOSITY_MAP = {
    "c01": "A equipe vem de uma sequência de 3 ou mais vitórias consecutivas.",
    "c02": "A equipe está invicta há 5 jogos ou mais.",
    "c03": "Vem sofrendo com uma sequência amarga de 3 ou mais derrotas.",
    "c04": "Não sabe o que é vencer há 5 jogos.",
    "c05": "Balançou as redes em todos os seus últimos 5 jogos.",
    "c06": "Não sofreu um único gol nas últimas 3 partidas.",
    "c07": "A defesa foi vazada em todas as últimas 5 partidas.",
    "c08": "A equipe aplicou uma goleada (3+ gols) no seu último jogo.",
    "c09": "Sofreu uma dura goleada (3+ gols) na última vez que entrou em campo.",
    "c10": "Possui aproveitamento de 100% nas últimas 5 partidas (tudo vitória).",

    "c11": "Já venceu múltiplas disputas de pênaltis na história, possuindo sangue frio.",
    "c12": "Tem um histórico sombrio e já sofreu eliminações em disputas de pênaltis repetidas vezes.",
    "c13": "No último jogo, converteu um pênalti durante o tempo regulamentar.",
    "c14": "Cometeu e sofreu um gol de pênalti na última partida.",
    "c15": "A última partida dessa equipe precisou ser decidida em uma exaustiva disputa de pênaltis.",

    "c16": "Possui histórico de 100% de aproveitamento contra esse exato adversário.",
    "c17": "Nunca conseguiu derrotar esse adversário em toda a história dos confrontos.",
    "c18": "A equipe já massacrou e aplicou uma goleada nesse adversário em encontros passados.",
    "c19": "O embate entre essas duas seleções costuma ser tão parelho que metade deles terminou empatado.",
    "c20": "Essas seleções nunca se enfrentaram antes. É um jogo que entrará para a história.",

    "c21": "A equipe é a nação anfitriã do torneio e tem o apoio incondicional de toda a torcida.",
    "c22": "Possui um assustador aproveitamento de mais de 70% de vitórias quando atua a Oeste de Greenwich (Américas).",
    "c23": "Quando atua no hemisfério Leste de Greenwich, seu aproveitamento é quase impecável.",
    "c24": "Essa equipe joga seu melhor futebol e esmaga adversários quando a temperatura fica na faixa ideal dos 19°C.",
    "c25": "A equipe apresenta mais vitórias sob temperaturas severas do que em dias amenos.",

    "c26": "Em jogos disputados nos sábados ou domingos, o aproveitamento desta equipe é esmagador (>70%).",
    "c27": "Brilha sob os holofotes nos dias úteis da semana, com mais de 70% de vitórias.",
    "c28": "Nas Copas tradicionais de Junho/Julho, costumam apresentar resultados soberanos e vitórias consistentes.",
    "c29": "Quando o torneio ocorre no final do ano (Nov-Dez), seu rendimento competitivo dispara para mais de 70%.",
    "c30": "O primeiro jogo disputado no mês frequentemente carrega alta tensão psicológica, e eles estão enfrentando esse momento hoje.",

    "c31": "No último jogo, a equipe estufou as redes de forma fulminante antes mesmo dos primeiros 15 minutos.",
    "c32": "Na última partida, a equipe entrou dormindo e tomou um gol relâmpago antes dos 15 minutos.",
    "c33": "Mostraram resiliência no jogo anterior, marcando um gol decisivo após os 85 minutos.",
    "c34": "Deixaram a vitória (ou empate) escapar no último jogo após sofrerem um gol nos minutos finais (>85').",
    "c35": "Contou com um erro bizarro do adversário no último jogo, vencendo um presente na forma de gol contra.",
    "c36": "Seu último jogo foi marcado por um trágico gol contra feito a favor do oponente.",
    "c37": "O histórico revela que a grande maioria de seus gols sempre ocorre antes do intervalo.",
    "c38": "Uma equipe de resistência — a imensa maioria dos seus gols são marcados castigando defesas cansadas no 2º tempo.",
    "c39": "No jogo mais recente, a equipe provou uma resiliência absurda ao sair perdendo e conquistar uma virada épica.",
    "c40": "A equipe vem psicologicamente abalada após sair ganhando no último jogo e, inexplicavelmente, tomar a virada.",

    "c41": "Ao longo da história, essa seleção possui uma assustadora média de mais de 2.0 gols marcados por jogo.",
    "c42": "É quase impossível vazar essa equipe, já que eles sofrem menos de 0.8 gols por partida historicamente.",
    "c43": "Uma equipe difícil de ser vencida, mas que ganha pouco. Mais de 30% da sua história se resume a empates.",
    "c44": "Um verdadeiro gigante do futebol mundial, carregando um winrate geral (all-time) acima de 60%.",
    "c45": "Considerada uma seleção muito pequena, o seu aproveitamento de vitórias geral na história não chega a 30%.",
    "c46": "Este time ostenta o peso de já ter disputado mais de 100 partidas históricas computadas em torneios da FIFA.",
    "c47": "Esta seleção está dando seus primeiros passos na elite (possui menos de 5 jogos documentados até hoje).",
    "c48": "Todos os jogos que envolvem essa seleção terminam, em média, com 3 ou mais gols (para eles ou contra eles).",
    "c49": "A torcida costuma dormir em suas partidas, cuja média histórica de gols totais despenca abaixo de 1.5.",
    "c50": "Estatística de ouro — em mais de 80% das vezes em que eles abrem o placar, a vitória do time está garantida.",
    
    "c51": "{player} vem chamando a atenção negativa na equipe, com {yellows} cartão(ões) amarelo(s){red_text}",
    "c52": "{player} é o grande maestro ofensivo recente do time, com participações diretas em gols ({goals} gols e {assists} assistências).",
    "c53": "{player} é alvo constante de faltas violentas; já foi derrubado mais de {fouled_count} vezes nas últimas partidas.",
    "c54": "{player} tem precisão letal! Na média, a cada {shots_needed} chutes que vão na direção do gol, um estufa a rede.",
    
    "c55": "A seleção teve que viajar cerca de {distance} km de avião desde a sua última partida de Copa do Mundo disputada em {last_city}.",
    "c56": "O goleiro {player} vive fase espetacular, defendendo {pct:.1f}% das finalizações adversárias.",
    "c57": "A equipe conta com muita experiência, tendo uma média de idade real em campo de {weighted_age:.1f} anos.",
    "c58": "A equipe aposta na juventude, com uma média de idade real em campo de apenas {weighted_age:.1f} anos.",
    "c59": "Cuidado nos primeiros minutos! Historicamente, {pct:.1f}% dos gols desta seleção em jogos oficiais saem antes dos 20 minutos.",
    "c60": "A seleção é letal no apagar das luzes. Historicamente, {pct:.1f}% dos seus gols em partidas oficiais acontecem após os 75 minutos."
}

FEATURE_TRANSLATIONS = {
    "home_elo": "Força Elo (Mandante)",
    "away_elo": "Força Elo (Visitante)",
    "home_team_code": "Time Mandante (ID)",
    "away_team_code": "Time Visitante (ID)",
    "month": "Mês da Partida",
    "weekday": "Dia da Semana",
    "oeste_greenwich": "Fuso Ocidental",
    "temp_proxima_19": "Clima Ideal (19°C)",
    "marcou_ate_15min": "Gol Rápido",
    "home_score": "Gols na Partida (M)",
    "away_score": "Gols na Partida (V)",
    "total_goals": "Total de Gols",
    "home_goals_scored": "Gols Feitos Hist. (M)",
    "away_goals_scored": "Gols Feitos Hist. (V)",
    "home_goals_conceded": "Gols Sofridos Hist. (M)",
    "away_goals_conceded": "Gols Sofridos Hist. (V)",
    "home_matches": "Total de Jogos (M)",
    "away_matches": "Total de Jogos (V)",
    "home_win_rate": "Taxa de Vitória (M)",
    "away_win_rate": "Taxa de Vitória (V)",
    "home_avg_goals": "Média de Gols (M)",
    "away_avg_goals": "Média de Gols (V)",
    "h2h_matches": "Confrontos Diretos",
    "h2h_home_wins": "Vitórias H2H (M)",
    "h2h_away_wins": "Vitórias H2H (V)",
    "h2h_draws": "Empates H2H",
}

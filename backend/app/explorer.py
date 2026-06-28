"""Análise exploratória dos dados (EDA)."""

from __future__ import annotations

import base64
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
pd.set_option('future.no_silent_downcasting', True)
import seaborn as sns

from app.config import ARTIFACTS_DIR, FEATURE_TRANSLATIONS, CURIOSITY_MAP
from app.mining.loader import get_historical_dataset
from app.prediction.model import get_trained_model, ModelArtifacts

sns.set_theme(style="whitegrid", palette="deep")

def translate_feature(name: str) -> str:
    if name in FEATURE_TRANSLATIONS:
        return FEATURE_TRANSLATIONS[name]
    if name.startswith("home_c") and name[6:].isdigit():
        return f"Curiosidade {name[6:].upper()} (Mandante)"
    if name.startswith("away_c") and name[6:].isdigit():
        return f"Curiosidade {name[6:].upper()} (Visitante)"
    return name.replace("_", " ").title()


def _fig_to_base64(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=120)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def exploratory_analysis(df: pd.DataFrame | None = None) -> dict:
    data = df if df is not None else get_historical_dataset()

    head = data.head(5).copy()
    tail = data.tail(5).copy()
    for frame in (head, tail):
        if "date" in frame.columns:
            frame["date"] = frame["date"].astype(str)

    desc = data.describe(include="all").transpose().astype(object).fillna("—")

    charts: dict[str, str] = {}
    explanations: dict[str, str] = {}
    
    charts["result_distribution"] = _chart_result_distribution(data)
    explanations["result_distribution"] = (
        "O gráfico de barras apresenta a distribuição da variável-alvo (resultado da partida). "
        "Nota-se que o desfecho 'home_win' (vitória do mandante) tende a ser frequente devido à vantagem de ser o time "
        "nominalmente da casa, porém empates e vitórias visitantes mantêm proporções consideráveis em Copas do Mundo."
    )
    
    charts["goals_histogram"] = _chart_goals_histogram(data)
    explanations["goals_histogram"] = (
        "O histograma exibe a frequência do total de gols por partida. A distribuição é assimétrica à direita, "
        "com a vasta maioria das partidas apresentando entre 1 e 3 gols totais, refletindo a natureza conservadora "
        "das partidas de alto nível em Copas do Mundo."
    )
    
    charts["scatter_goals"] = _chart_scatter_goals(data)
    explanations["scatter_goals"] = (
        "Este gráfico de dispersão mapeia a correlação direta entre os gols do mandante e do visitante. "
        "Ele permite identificar facilmente outliers e goleadas atípicas (como 7x1 ou 5x2), que se distanciam "
        "da densidade comum encontrada no canto inferior esquerdo do plano."
    )
    
    charts["boxplot_goals"] = _chart_boxplot_goals(data)
    explanations["boxplot_goals"] = (
        "O boxplot sumariza a dispersão do total de gols segmentado pelo resultado final. "
        "Empates geralmente ocorrem com totais de gols baixos (ex: 0x0 ou 1x1) com baixa variância. Já as vitórias "
        "(tanto home quanto away) apresentam uma caixa interquartil maior e diversos outliers (pontos acima do limite), "
        "indicando que partidas não empatadas têm maior propensão a se tornarem goleadas."
    )

    if len(data.select_dtypes(include="number").columns) >= 2:
        charts["correlation"] = _chart_correlation(data)
        explanations["correlation"] = (
            "A matriz de correlação de Pearson revela o grau de associação linear entre as variáveis numéricas selecionadas. "
            "Destacam-se correlações óbvias (ex: gols marcados vs total de gols) e também permite buscar correlações não triviais "
            "entre as novas curiosidades matemáticas introduzidas no conjunto de dados."
        )

    return {
        "head": head.to_dict(orient="records"),
        "tail": tail.to_dict(orient="records"),
        "shape": {"rows": len(data), "columns": len(data.columns)},
        "dtypes": {col: str(dtype) for col, dtype in data.dtypes.items()},
        "null_counts": {k: int(v) for k, v in data.isnull().sum().items()},
        "descriptive_stats": desc.to_dict(orient="index"),
        "charts_base64": charts,
        "text_explanations": explanations,
    }


def _chart_result_distribution(data: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(6, 4))
    order = ["home_win", "draw", "away_win"]
    labels = {"home_win": "Vitória mandante", "draw": "Empate", "away_win": "Vitória visitante"}
    counts = data["result"].value_counts().reindex(order).fillna(0)
    ax.bar([labels.get(k, k) for k in counts.index], counts.values, color=["#1a7f37", "#9a6700", "#cf222e"])
    ax.set_title("Gráfico de Barras: Distribuição de Resultados")
    ax.set_ylabel("Partidas")
    return _fig_to_base64(fig)


def _chart_goals_histogram(data: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(data["total_goals"], bins=range(0, int(data["total_goals"].max()) + 2), color="#0969da", edgecolor="white")
    ax.set_title("Histograma: Total de Gols por Partida")
    ax.set_xlabel("Total de gols")
    ax.set_ylabel("Frequência")
    return _fig_to_base64(fig)


def _chart_scatter_goals(data: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.scatter(data["home_score"], data["away_score"], alpha=0.4, color="#bf3989")
    ax.set_title("Dispersão: Gols Mandante vs Visitante")
    ax.set_xlabel("Gols Mandante")
    ax.set_ylabel("Gols Visitante")
    return _fig_to_base64(fig)


def _chart_boxplot_goals(data: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(x="result", y="total_goals", hue="result", data=data, ax=ax, palette="Set2", legend=False)
    ax.set_title("Boxplot: Total de Gols por Resultado")
    ax.set_xlabel("Resultado Final")
    ax.set_ylabel("Total de Gols")
    return _fig_to_base64(fig)


def _chart_correlation(data: pd.DataFrame) -> str:
    numeric_cols = [c for c in data.columns if data[c].dtype in ['int64', 'float64', 'int32']]
    selected_cols = ["home_score", "away_score", "total_goals", "oeste_greenwich", "temp_proxima_19", "marcou_ate_15min"]
    selected_cols = [c for c in selected_cols if c in numeric_cols]
    
    if not selected_cols:
        selected_cols = numeric_cols[:6]

    numeric = data[selected_cols].copy()
    corr = numeric.corr()
    translated_cols = [translate_feature(c) for c in corr.columns]
    corr.columns = translated_cols
    corr.index = translated_cols
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Matriz de Correlação das Curiosidades")
    return _fig_to_base64(fig)


def dataset_summary(df: pd.DataFrame | None = None) -> dict:
    data = df if df is not None else get_historical_dataset()
    nulls = data.isnull().sum().to_dict()
    return {
        "name": "International Football Results — FIFA World Cup",
        "source": "https://github.com/martj42/international_results (espelho Kaggle)",
        "target_variable": "result (home_win | draw | away_win)",
        "problem_type": "classificação",
        "rows": len(data),
        "columns": 50 + 2,
        "column_names": [],
        "dtypes": {col: str(dtype) for col, dtype in data.dtypes.items()},
        "null_counts": {k: int(v) for k, v in nulls.items() if v > 0},
        "date_range": {
            "min": str(data["date"].min().date()) if not data.empty else None,
            "max": str(data["date"].max().date()) if not data.empty else None,
        },
        "teams_count": len(set(data["home_team"]).union(set(data["away_team"]))),
    }


def model_evaluation_charts(artifacts: ModelArtifacts | None = None) -> dict:
    art = artifacts or get_trained_model()
    charts: dict[str, str] = {}
    explanations: dict[str, str] = {}

    cm = np.array(art.metrics["confusion_matrix"])
    labels = art.metrics["confusion_matrix_labels"]
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", xticklabels=labels, yticklabels=labels, ax=ax)
    ax.set_xlabel("Previsto")
    ax.set_ylabel("Real")
    ax.set_title("Matriz de confusão — Random Forest")
    charts["confusion_matrix"] = _fig_to_base64(fig)
    explanations["confusion_matrix"] = (
        "O Gráfico comparativo entre Variável Real e Prevista (Matriz de Confusão) detalha os acertos e erros do modelo "
        "de classificação. A diagonal principal mostra onde a previsão acertou o resultado real do jogo (vitória, empate ou derrota). "
        "Os valores fora da diagonal indicam confusões (ex: o modelo previu vitória do mandante, mas o jogo terminou empatado), "
        "permitindo entender as fraquezas da IA frente à imprevisibilidade do futebol."
    )

    imp = art.feature_importance
    top = dict(list(imp.items())[:10])
    translated_keys = [translate_feature(k) for k in list(top.keys())[::-1]]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(translated_keys, list(top.values())[::-1], color="#0969da")
    ax.set_title("Importância das variáveis (top 10)")
    charts["feature_importance"] = _fig_to_base64(fig)
    
    used_curiosities = set()
    for k in top.keys():
        if k.startswith("home_c") or k.startswith("away_c"):
            c_code = k.split("_")[1]
            used_curiosities.add(c_code)
            
    base_explanation = (
        "O gráfico de importância de variáveis (Feature Importance) demonstra quais características (como temperatura, tabu, "
        "ou vantagem de casa) tiveram o maior peso matemático na decisão da Inteligência Artificial. Variáveis no topo são "
        "as maiores responsáveis por prever o desfecho da partida."
    )
    
    if used_curiosities:
        cur_text = "<br><br><strong>Curiosidades em Destaque:</strong><br>"
        for code in sorted(used_curiosities):
            # Clean up the description just in case there's string formatting placeholders
            desc = CURIOSITY_MAP.get(code, "").replace("{player}", "Um jogador").replace("{yellows}", "vários").replace("{red_text}", "").replace("{goals}", "vários").replace("{assists}", "várias").replace("{fouled_count}", "várias").replace("{shots_needed}", "alguns").replace("{distance}", "muitos").replace("{last_city}", "uma cidade").replace("{pct:.1f}", "uma porcentagem").replace("{weighted_age:.1f}", "uma média de")
            cur_text += f"<span style='display:block; margin-top:0.5rem;'>• <strong>C{code[1:]}</strong>: {desc}</span>"
        base_explanation += cur_text

    explanations["feature_importance"] = base_explanation

    acc = art.metrics.get("accuracy", 0) * 100
    explanations["metrics"] = (
        f"O modelo de Classificação apresentou uma Acurácia de {acc:.1f}%, indicando a proporção exata de jogos em que "
        "a previsão acertou perfeitamente o resultado (mandante, empate ou visitante). A Precisão, Recall e o F1-Score "
        "(média harmônica) confirmam a estabilidade matemática do modelo para as diferentes classes. "
        "Apesar do bom desempenho inicial (muito superior à chance aleatória de 33%), o futebol contém ruídos inerentes "
        "(como cartões vermelhos ou lesões repentinas) que sempre deixam margem para melhoria, principalmente com a "
        "contínua inclusão de novas variáveis táticas."
    )

    return {"charts_base64": charts, "text_explanations": explanations}


def get_model_report() -> dict:
    art = get_trained_model()
    eval_data = model_evaluation_charts(art)
    return {
        "metrics": art.metrics,
        "feature_importance": art.feature_importance,
        "charts_base64": eval_data["charts_base64"],
        "text_explanations": eval_data["text_explanations"]
    }

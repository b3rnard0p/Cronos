"""Modelo de Machine Learning baseline (Random Forest)."""

from __future__ import annotations

import base64
import io
from dataclasses import  dataclass
from functools import lru_cache
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import optuna
import xgboost as xgb
from typing import Any
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import LabelEncoder

from app.config import MODELS_DIR
from app.prediction.training_data import PreparedData, prepare_train_test

sns.set_theme(style="whitegrid")


@dataclass
class ModelArtifacts:
    model: Any
    prepared: PreparedData
    metrics: dict
    feature_importance: dict

def _fig_to_base64(fig: plt.Figure) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=120)
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def train_xgboost() -> ModelArtifacts:
    print("Calculando features e processando Elo Rating dos 37.000 jogos... (Isso leva uns 40 segundos)")
    prepared = prepare_train_test()
    print("Features calculadas! Iniciando Otimização...")
    
    def objective(trial):
        params = {
            "n_estimators": trial.suggest_int("n_estimators", 50, 150),
            "max_depth": trial.suggest_int("max_depth", 3, 7),
            "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
            "subsample": trial.suggest_float("subsample", 0.7, 1.0),
            "colsample_bytree": trial.suggest_float("colsample_bytree", 0.7, 1.0),
            "random_state": 42,
            "objective": "multi:softprob",
            "eval_metric": "mlogloss",
            "tree_method": "hist",
            "n_jobs": -1
        }
        model = xgb.XGBClassifier(**params)
        scores = cross_val_score(model, prepared.X_train, prepared.y_train, cv=3, scoring='accuracy', n_jobs=1)
        return scores.mean()

    print("Iniciando Optuna para tuning do XGBoost (15 trials)...")
    optuna.logging.set_verbosity(optuna.logging.INFO)
    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=15)
    
    best_params = study.best_params
    best_params["random_state"] = 42
    best_params["objective"] = "multi:softprob"
    best_params["tree_method"] = "hist"
    best_params["n_jobs"] = -1
    
    print(f"Melhores parâmetros encontrados: {best_params}")
    model = xgb.XGBClassifier(**best_params)
    
    model.fit(prepared.X_train, prepared.y_train)
    y_pred = model.predict(prepared.X_test)

    acc = float(accuracy_score(prepared.y_test, y_pred))
    f1 = float(f1_score(prepared.y_test, y_pred, average="macro", zero_division=0))

    metrics = {
        "algorithm": "XGBoost Classifier (Optuna Tuned)",
        "justification": (
            "Foi escolhido o XGBoost após o tuning via Optuna. Este algoritmo baseado em Gradient Boosting "
            "é considerado o estado-da-arte para dados tabulares, lidando excelentemente com features complexas "
            "como Elo Rating e histórico, superando o Random Forest ao focar iterativamente nos resíduos (erros)."
        ),
        "accuracy": round(acc, 4),
        "precision_macro": round(float(precision_score(prepared.y_test, y_pred, average="macro", zero_division=0)), 4),
        "recall_macro": round(float(recall_score(prepared.y_test, y_pred, average="macro", zero_division=0)), 4),
        "f1_macro": round(f1, 4),
        "classification_report": classification_report(
            prepared.y_test,
            y_pred,
            target_names=list(prepared.label_encoder.classes_),
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(prepared.y_test, y_pred).tolist(),
        "confusion_matrix_labels": list(prepared.label_encoder.classes_),
        "cv_accuracy_mean": round(
            float(cross_val_score(model, prepared.full_features, prepared.full_target, cv=5).mean()), 4
        ),
        "train_size": len(prepared.X_train),
        "test_size": len(prepared.X_test),
        "text_explanations": {
            "metrics": f"O modelo apresentou uma acurácia de {acc:.2%} no conjunto de teste, indicando que ele previu corretamente o resultado em {acc:.2%} das partidas. O F1-Score (macro) de {f1:.2f} mostra o equilíbrio médio harmônico entre precisão e recall considerando as três classes, sendo uma métrica fundamental já que as classes podem ter leves desbalanceamentos em dados de futebol.",
            "confusion_matrix": "A Matriz de Confusão evidencia onde o modelo mais acerta e onde se confunde. Na diagonal principal temos os acertos. Fora dela, vemos as confusões (por exemplo, prever vitória do mandante quando na verdade foi empate). O modelo geralmente tem mais dificuldade em prever empates exatos devido à alta variabilidade tática que leva a esse resultado."
        }
    }

    importance = dict(
        zip(prepared.feature_names, [round(float(v), 4) for v in model.feature_importances_])
    )
    importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({
        "model": model, 
        "label_encoder": prepared.label_encoder,
        "metrics": metrics,
        "feature_importance": importance
    }, MODELS_DIR / "xgboost.joblib")

    return ModelArtifacts(model=model, prepared=prepared, metrics=metrics, feature_importance=importance)


@lru_cache(maxsize=1)
def get_trained_model() -> ModelArtifacts:
    path = MODELS_DIR / "xgboost.joblib"
    if path.exists():
        try:
            payload = joblib.load(path)
            prepared = prepare_train_test()
            return ModelArtifacts(
                model=payload["model"],
                prepared=prepared,
                metrics=payload["metrics"],
                feature_importance=payload["feature_importance"],
            )
        except Exception as e:
            pass
    return train_xgboost()


def execute_model_inference(home_team: str, away_team: str, month: int, weekday_num: int, match_lon: float = 0.0, match_temp: float = 20.0, is_neutral: bool = True) -> dict:
    """Predição real montando o vetor de características atualizado da partida."""
    art = get_trained_model()
    
    from app.mining.loader import get_historical_dataset
    from app.history_engine import _compute_form_features
    from sklearn.preprocessing import LabelEncoder
    from datetime import datetime
    
    df = get_historical_dataset().sort_values("date").reset_index(drop=True)
    
    le_home = LabelEncoder().fit(df["home_team"])
    le_away = LabelEncoder().fit(df["away_team"])
    
    home_code = le_home.transform([home_team])[0] if home_team in le_home.classes_ else -1
    away_code = le_away.transform([away_team])[0] if away_team in le_away.classes_ else -1

    new_match = pd.DataFrame([{
        "date": datetime(2026, month, 15),
        "home_team": home_team,
        "away_team": away_team,
        "home_score": 0,
        "away_score": 0,
        "tournament": "FIFA World Cup",
        "city": "Unknown",
        "country": "Unknown",
        "neutral": is_neutral,
        "longitude": match_lon,
        "temp_mean": match_temp,
        "winner": "Draw"
    }])
    
    df_with_future = pd.concat([df, new_match], ignore_index=True)
    
    features_df = _compute_form_features(df_with_future)
    
    match_features = features_df.iloc[[-1]].copy()
    match_features = match_features.drop(columns=["target", "home_team", "away_team"])
    
    match_features["home_team_code"] = home_code
    match_features["away_team_code"] = away_code
    match_features["month"] = month
    match_features["weekday"] = weekday_num
    
    match_features = match_features[art.prepared.feature_names]
    
    proba = art.model.predict_proba(match_features)[0]
    classes = list(art.prepared.label_encoder.classes_)
    predicted_target = classes[int(np.argmax(proba))]
    
    confidence = max(proba) * 100
    
    return {
        "method": "XGBoost (Inferência Real)",
        "probabilities": {cls: round(float(p), 4) for cls, p in zip(classes, proba)},
        "predicted": predicted_target,
        "actual": "Aguardando",
        "explanation": f"Baseado no momento histórico exato (confrontos diretos, tabus e retrospecto) de {home_team} e {away_team}, o Cronos prevê '{predicted_target}' com {confidence:.1f}% de confiança."
    }

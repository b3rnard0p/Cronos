"""Preparação dos dados para o treinamento do ML."""

from dataclasses import dataclass
from functools import lru_cache

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from app.mining.loader import get_historical_dataset
from app.history_engine import _compute_form_features


@dataclass
class PreparedData:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    feature_names: list[str]
    label_encoder: LabelEncoder
    full_features: pd.DataFrame
    full_target: pd.Series


@lru_cache(maxsize=1)
def build_feature_matrix_cached() -> tuple[pd.DataFrame, pd.Series]:
    data = get_historical_dataset().sort_values("date").reset_index(drop=True)
    features = _compute_form_features(data)
    target = features.pop("target")
    team_cols = features[["home_team", "away_team"]]
    numeric = features.drop(columns=["home_team", "away_team"])

    for col in ["home_team", "away_team"]:
        le = LabelEncoder()
        numeric[f"{col}_code"] = le.fit_transform(team_cols[col])

    return numeric, target


def build_feature_matrix(df: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.Series]:
    if df is not None:
        data = df.sort_values("date").reset_index(drop=True)
        features = _compute_form_features(data)
        target = features.pop("target")
        team_cols = features[["home_team", "away_team"]]
        numeric = features.drop(columns=["home_team", "away_team"])
        for col in ["home_team", "away_team"]:
            le = LabelEncoder()
            numeric[f"{col}_code"] = le.fit_transform(team_cols[col])
        return numeric, target
    return build_feature_matrix_cached()


def prepare_train_test(test_size: float = 0.2, random_state: int = 42) -> PreparedData:
    X, y = build_feature_matrix()
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=test_size, random_state=random_state, stratify=y_encoded
    )

    return PreparedData(
        X_train=X_train.reset_index(drop=True),
        X_test=X_test.reset_index(drop=True),
        y_train=pd.Series(y_train),
        y_test=pd.Series(y_test),
        feature_names=list(X.columns),
        label_encoder=le,
        full_features=X,
        full_target=pd.Series(y_encoded),
    )

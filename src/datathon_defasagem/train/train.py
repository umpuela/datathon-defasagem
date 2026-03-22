import json
import logging
import sqlite3
from datetime import datetime

import joblib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, precision_recall_curve
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

from datathon_defasagem.config import settings

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def load_data(table_name: str) -> pd.DataFrame:
    with sqlite3.connect(settings.gold_db_path) as conn:
        return pd.read_sql(f"SELECT * FROM {table_name}", conn)


def build_pipeline() -> ImbPipeline:
    ordinal_cols = ["pedra_atual"]
    nominal_cols = ["genero", "instituicao_de_ensino"]
    stone_categories = ["Quartzo", "Ágata", "Amestista", "Topázio"]
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "ord",
                OrdinalEncoder(
                    categories=[stone_categories],
                    handle_unknown="use_encoded_value",
                    unknown_value=-1,
                ),
                ordinal_cols,
            ),
            ("nom", OneHotEncoder(drop="first", sparse_output=False), nominal_cols),
        ],
        remainder="passthrough",
        verbose_feature_names_out=False,
    )

    return ImbPipeline(
        [
            ("preprocessor", preprocessor),
            ("smote", SMOTE(random_state=settings.random_state)),
            (
                "rf",
                RandomForestClassifier(
                    n_estimators=200, max_depth=10, random_state=settings.random_state
                ),
            ),
        ]
    )


def find_best_threshold(
    y_true: np.ndarray, y_probs: np.ndarray, target_recall: float = 0.80
) -> float:
    """Achar o ponto de corte para priorizar o Recall."""
    _, recalls, thresholds = precision_recall_curve(y_true, y_probs)
    idx = np.where(recalls >= target_recall)[0][-1]
    return float(thresholds[idx])


def evaluate_model(pipeline: ImbPipeline, X_test, y_test) -> tuple[float, dict]:
    """Calcula métricas e o melhor threshold para Recall."""
    y_probs = pipeline.predict_proba(X_test)[:, 1]
    best_thresh = find_best_threshold(y_test, y_probs, target_recall=0.80)

    y_pred = (y_probs >= best_thresh).astype(int)
    report = classification_report(y_test, y_pred, output_dict=True)

    metrics = {
        "date": datetime.now().isoformat(),
        "threshold": best_thresh,
        "classification_report": report,
    }
    return best_thresh, metrics


def save_assets(bundle: dict, metrics: dict) -> None:
    """Salva o modelo (.pkl) e as métricas (.json)."""
    settings.model_path.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(bundle, settings.model_path)

    with open(settings.metrics_path, "w") as f:
        json.dump(metrics, f, indent=4)

    logging.info(f"Modelo salvo em: {settings.model_path}")
    logging.info(f"Métricas salvas em: {settings.metrics_path}")


def run_training() -> None:
    """Orquestrador do treino."""
    df = load_data(table_name="ml_gold")

    features_to_drop = [
        "ra",
        "ano_ingresso",
        "ano_nasc",
        "defasagem",
        "delta_defasagem",
        "inde_atual",
        "delta_inde",
        "atingiu_pv",
        "ct",
        "cf",
        "cg",
        "matematica",
        "portugues",
        "ingles",
    ]
    X = df.drop(columns="risco_defasagem")
    y = df["risco_defasagem"]

    gss = GroupShuffleSplit(
        n_splits=1, test_size=settings.test_size, random_state=settings.random_state
    )
    train_idx, test_idx = next(gss.split(X, y, groups=df["ra"]))

    X_train_full, X_test_full = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    X_train = X_train_full.drop(
        columns=[c for c in features_to_drop if c in X_train_full.columns]
    )
    X_test = X_test_full.drop(
        columns=[c for c in features_to_drop if c in X_test_full.columns]
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    threshold, metrics = evaluate_model(pipeline, X_test, y_test)

    bundle = {
        "pipeline": pipeline,
        "threshold": threshold,
        "features_in": X_train.columns.tolist(),
    }
    save_assets(bundle, metrics)


if __name__ == "__main__":
    run_training()

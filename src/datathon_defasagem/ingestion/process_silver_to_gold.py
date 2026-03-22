import logging
import sqlite3
from typing import Any

import numpy as np
import pandas as pd

from datathon_defasagem.config import settings

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def apply_feature_engineering(df: pd.DataFrame) -> pd.DataFrame:
    """Calculates bond years, education levels and dynamic deltas."""
    logger.info("Applying Feature Engineering...")
    df = df.sort_values(["ra", "ano_ref"]).reset_index(drop=True)

    df["qtd_anos_vinculo"] = df["ano_ref"] - df["ano_ingresso"]

    grade_map = {
        0: "Fundamental I",
        1: "Fundamental I",
        2: "Fundamental I",
        3: "Fundamental II",
        4: "Fundamental II",
        5: "Médio",
        6: "Médio",
        7: "Médio",
        8: "Superior",
        9: "Superior",
    }
    df["nivel_ensino"] = df["fase"].map(grade_map)

    df["delta_defasagem"] = df.groupby("ra")["defasagem"].diff()

    def get_current_val(row: pd.Series, prefix: str) -> Any:
        col = f"{prefix}_{int(row['ano_ref'])}"
        return row[col] if col in row.index else np.nan

    df["inde_atual"] = df.apply(lambda r: get_current_val(r, "inde"), axis=1)
    df["pedra_atual"] = df.apply(lambda r: get_current_val(r, "pedra"), axis=1)

    df["delta_inde"] = df.groupby("ra")["inde_atual"].diff()

    df["risco_defasagem"] = np.where(
        (df["delta_defasagem"] <= -1.0) | (df["delta_inde"] <= -1.0), 1, 0
    )

    return df


def build_bi_tables(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Creates the Star Schema (Dimensions and Facts) for Dashboarding."""
    logger.info("Building BI Tables (Star Schema)...")

    cols_cadastral = [
        "ra",
        "nome_anonimizado",
        "genero",
        "ano_nasc",
        "ano_ingresso",
        "escola",
        "instituicao_de_ensino",
    ]
    dim_students = (
        df.sort_values("ano_ref")
        .drop_duplicates("ra", keep="last")[cols_cadastral]
        .reset_index(drop=True)
    )

    cols_fact = [
        "ra",
        "ano_ref",
        "qtd_anos_vinculo",
        "fase",
        "fase_ideal",
        "defasagem",
        "nivel_ensino",
        "pedra_atual",
        "inde_atual",
        "ida",
        "ieg",
        "iaa",
        "ips",
        "ipp",
        "ipv",
        "cg",
        "cf",
        "ct",
        "matematica",
        "portugues",
        "ingles",
    ]
    fact_performance = (
        df[cols_fact].sort_values(["ra", "ano_ref"]).reset_index(drop=True)
    )

    return dim_students, fact_performance


def build_ml_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepares a clean table specifically for ML training,
    removing records with missing targets.
    """
    logger.info("Building ML Training Table...")
    cols_ml = [
        "ra",
        "genero",
        "ano_ref",
        "instituicao_de_ensino",
        "ano_ingresso",
        "ano_nasc",
        "qtd_anos_vinculo",
        "fase",
        "defasagem",
        "delta_defasagem",
        "pedra_atual",
        "inde_atual",
        "delta_inde",
        "ian",
        "ida",
        "ieg",
        "iaa",
        "ips",
        "ipp",
        "ipv",
        "atingiu_pv",
        "cg",
        "cf",
        "ct",
        "matematica",
        "portugues",
        "ingles",
        "risco_defasagem",
    ]

    ml_gold = df.dropna(subset=["inde_atual", "pedra_atual"]).copy()

    return ml_gold[cols_ml].sort_values(["ra", "ano_ref"]).reset_index(drop=True)


def process_silver_to_gold() -> None:
    """Orchestrates the Silver to Gold transformation."""
    try:
        df_silver = pd.read_csv(settings.silver_file)
        df_enriched = apply_feature_engineering(df_silver)

        dim_students, fact_performance = build_bi_tables(df_enriched)
        ml_gold = build_ml_table(df_enriched)

        settings.gold_db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(settings.gold_db_path) as conn:
            dim_students.to_sql("dim_students", conn, if_exists="replace", index=False)
            fact_performance.to_sql(
                "fact_performance", conn, if_exists="replace", index=False
            )
            ml_gold.to_sql("ml_gold", conn, if_exists="replace", index=False)

        logger.info(f"Gold Layer updated successfully in {settings.gold_db_path}")

    except Exception as e:
        logger.error(f"Pipeline Gold failed: {e}")
        raise


if __name__ == "__main__":
    process_silver_to_gold()

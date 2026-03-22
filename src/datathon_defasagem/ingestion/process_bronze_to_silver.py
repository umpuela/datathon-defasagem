import logging
import re
import sys
from pathlib import Path

import gdown
import numpy as np
import pandas as pd
from unidecode import unidecode

from datathon_defasagem.config import settings

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


SCHEMA: dict[str, str] = {
    # Students identifiers
    "ra": "object",
    "nome_anonimizado": "object",
    "genero": "object",
    "data_de_nasc": "datetime64[us]",
    "ano_nasc": "int64",
    "idade": "int64",
    "ano_ingresso": "int64",
    "ano_ref": "int64",
    "escola": "object",
    "instituicao_de_ensino": "object",
    "fase": "int64",
    "turma": "object",
    "fase_ideal": "object",
    "defasagem": "int64",
    # Indicators
    "pedra_2020": "object",
    "pedra_2021": "object",
    "pedra_2022": "object",
    "pedra_2023": "object",
    "pedra_2024": "object",
    "inde_2022": "float64",
    "inde_2023": "float64",
    "inde_2024": "float64",
    "ida": "float64",
    "ieg": "float64",
    "iaa": "float64",
    "ips": "float64",
    "ipp": "float64",
    "ipv": "float64",
    "ian": "float64",
    # Subjects
    "matematica": "float64",
    "portugues": "float64",
    "ingles": "float64",
    # Rankings
    "cg": "Int64",
    "cf": "Int64",
    "ct": "Int64",
    # Psychological Evaluations
    "no_av": "float64",
    "indicado": "object",
    "atingiu_pv": "object",
    "avaliador1": "object",
    "rec_av1": "object",
    "avaliador2": "object",
    "rec_av2": "object",
    "avaliador3": "object",
    "rec_av3": "object",
    "avaliador4": "object",
    "rec_av4": "object",
    "avaliador5": "object",
    "avaliador6": "object",
    "rec_psicologia": "object",
    "ativo/_inativo": "object",
    "destaque_ipv": "object",
    "destaque_ida": "object",
    "destaque_ieg": "object",
}


def download_from_gdrive(
    file_id: str, output_path: Path, file_type: str = "file"
) -> None:
    """Downloads a file from Google Drive using gdown."""
    endpoints = {
        "sheet": "spreadsheets/d/{id}/export?format=xlsx",
        "doc": "document/d/{id}/export?format=docx",
        "slide": "presentation/d/{id}/export?format=pptx",
        "file": "uc?id={id}",
    }
    domain = "docs.google.com" if file_type == "sheet" else "drive.google.com"
    base_url = endpoints.get(file_type, endpoints["file"])
    url = f"https://{domain}/{base_url.format(id=file_id)}"

    logger.info(f"Downloading {output_path.name}...")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    gdown.download(url, str(output_path), quiet=True, fuzzy=True)


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Standardizes column names to snake_case and removes accents."""
    rename_map = {
        "Matem": "matematica",
        "Mat": "matematica",
        "Portug": "portugues",
        "Por": "portugues",
        "Inglês": "ingles",
        "Ing": "ingles",
        "Defas": "defasagem",
        "Nome": "nome_anonimizado",
        "Idade 22": "idade",
    }

    df.rename(columns=rename_map, inplace=True, errors="ignore")
    df.columns = [
        unidecode(str(col)).strip().lower().replace(" ", "_") for col in df.columns
    ]

    return df


def fix_year_suffixes(df: pd.DataFrame) -> pd.DataFrame:
    """Normalizes year suffixes in columns to 4 digits (e.g., _22 to _2022)."""
    new_mapping = {}
    for col in df.columns:
        if col.startswith(("pedra", "inde")):
            if df[col].isna().all():
                df.drop(columns=col, inplace=True)

            parts = col.split("_")
            suffix = parts[-1]
            if suffix.isdigit() and len(suffix) == 2:
                new_mapping[col] = "_".join(parts[:-1]) + f"_20{suffix}"

    return df.rename(columns=new_mapping)


def merge_duplicated_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Merges columns with .1, .2 suffixes created during Excel import."""
    duplicated_cols = [col for col in df.columns if re.search(r"\.\d+$", col)]

    for dup_col in duplicated_cols:
        original_col = re.sub(r"\.\d+$", "", dup_col)
        if original_col in df.columns:
            df[original_col] = df[original_col].fillna(df[dup_col])
            df.drop(columns=[dup_col], inplace=True)

    return df


def apply_institutional_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """Maps school and institution types to standardized categories."""
    school_map = {
        "Rede Decisão": "Rede Decisão - Unidade União",
        "Escola JP II": "Escola João Paulo II",
        "Concluiu o 3º EM": "Concluiu o 3º EM",
    }

    inst_map = {
        "Escola Pública": "Pública",
        "Rede Decisão": "Privada",
        "Escola JP II": "Privada",
        "Privada - Programa de Apadrinhamento": "Privada",
        "Privada - Programa de apadrinhamento": "Privada",
        "Privada *Parcerias com Bolsa 100%": "Privada",
        "Privada - Pagamento por *Empresa Parceira": "Privada",
        "Concluiu o 3º EM": "Concluído",
        "Bolsista Universitário *Formado (a)": "Concluído",
        "Nenhuma das opções acima": "Não Informado",
    }

    if "escola" not in df.columns:
        df["escola"] = df["instituicao_de_ensino"].map(school_map)
    df["escola"] = df["escola"].fillna("Não Informado")

    if "instituicao_de_ensino" in df.columns:
        df["instituicao_de_ensino"] = (
            df["instituicao_de_ensino"].replace(inst_map).fillna("Não Informado")
        )

    return df


def apply_phase_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """Maps school phases to standardized numbers."""
    phase_map = {"ALFA": "0"}
    if "fase" in df.columns:
        df["fase"] = df["fase"].astype(str).str.upper().replace(phase_map)
        df["fase"] = df["fase"].str.extract(r"(\d+)").fillna("0")
        df["fase"] = df["fase"].astype(int)

    return df


def apply_gender_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """Maps genders to standardized categories."""
    gender_map = {"Menina": "Feminino", "Menino": "Masculino"}
    if "genero" in df.columns:
        df["genero"] = df["genero"].astype(str).replace(gender_map)

    return df


def apply_stone_mapping(df: pd.DataFrame) -> pd.DataFrame:
    """Maps stones to standardized categories."""
    stone_map = {
        "Agata": "Ágata",
        "Topazio": "Topázio",
        "INCLUIR": np.nan,
        "nan": np.nan,
    }
    for col in df.columns:
        if col.startswith("pedra"):
            df[col] = df[col].astype(str).replace(stone_map)

    return df


def extract_birth_year_and_age(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Extract birth year from date of birth and calculate age."""
    if "data_de_nasc" in df.columns:
        df["data_de_nasc"] = pd.to_datetime(df["data_de_nasc"])
        df["ano_nasc"] = df["data_de_nasc"].dt.year

    df["idade"] = year - df["ano_nasc"]

    return df


def clip_indicators(df: pd.DataFrame) -> pd.DataFrame:
    cols_indicators = ["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]
    for col in cols_indicators:
        need_to_round = (df[col] > 10.0) & (df[col] <= 10.1) | (df[col] < 0)
        if need_to_round.any():
            df.loc[need_to_round, col] = df.loc[need_to_round, col].clip(0, 10).round(2)
            logging.info(
                f"Rounded {need_to_round.sum()} values out of scale (0-10) in {col}."
            )

        outliers = (df[col] > 10.0) | (df[col] < 0)
        if outliers.any():
            df.loc[outliers, col] = pd.NA
            logging.info(f"Nulled {outliers.sum()} absurd values in {col}.")

    return df


def recover_ipp(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Recover psychopedagogical evaluations scores based on INDE formula."""
    cols_formula = [f"inde_{year}", "ian", "ida", "ieg", "iaa", "ips", "ipv"]
    for col in cols_formula:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "ipp" not in df.columns:
        indicators_sum = (
            (df["ian"] * 0.1)
            + (df["ida"] * 0.2)
            + (df["ieg"] * 0.2)
            + (df["iaa"] * 0.1)
            + (df["ips"] * 0.1)
            + (df["ipv"] * 0.2)
        )

        df["ipp"] = ((df[f"inde_{year}"] - indicators_sum) / 0.1).round(2)
        df.loc[df["ipp"] < 0, "ipp"] = 0

    return df


def recover_rankings(df: pd.DataFrame, year: int) -> pd.DataFrame:
    col_rankings = ["cg", "cf", "ct"]
    col_inde = f"inde_{year}"
    df[col_inde] = pd.to_numeric(df[col_inde], errors="coerce")

    empty_ranking = all(
        col not in df.columns or df[col].isna().all() for col in col_rankings
    )

    if empty_ranking:
        logging.info(f"Calculating rankings for year {year}")
        df["cg"] = df[col_inde].rank(method="min", ascending=False).astype("Int64")
        df["cf"] = (
            df.groupby("fase")[col_inde]
            .rank(method="min", ascending=False)
            .astype("Int64")
        )
        df["ct"] = (
            df.groupby("turma")[col_inde]
            .rank(method="min", ascending=False)
            .astype("Int64")
        )

    return df


def validate_silver_schema(df: pd.DataFrame, schema: dict[str, str]) -> pd.DataFrame:
    """
    Validates if the DataFrame matches the expected schema and log issues.
    Raises ValueError if critical columns are missing.
    """
    logger.info("Starting schema validation...")

    missing_cols = set(schema.keys()) - set(df.columns)
    if missing_cols:
        logger.warning(f"Missing columns in DataFrame: {missing_cols}")

    for col, dtype in schema.items():
        if df[col].dtype != dtype:
            logging.warning(f"{col} should be {dtype}, but is {df[col].dtype}.")

    duplicates = df.duplicated().sum()
    if duplicates > 0:
        logger.warning(f"Found {duplicates} duplicate rows. Dropping them...")
        df.drop_duplicates(inplace=True)

    if df["ra"].isna().any():
        logging.warning("RA should not contain null values.")

    logger.info("Schema validation and casting completed.")
    return df


def process_bronze_to_silver() -> None:
    """Orchestrates the Bronze to Silver transformation."""
    if not settings.dataset_id or not settings.dictionary_id:
        logging.critical(
            "Environment variables 'DATASET_ID' and 'DICTIONARY_ID' must be definied."
        )
        sys.exit(1)

    download_from_gdrive(settings.dataset_id, settings.dataset_file, "sheet")
    download_from_gdrive(settings.dictionary_id, settings.dictionary_file)

    raw_dict = pd.read_excel(
        settings.dataset_file, sheet_name=["PEDE2022", "PEDE2023", "PEDE2024"]
    )

    processed_dfs = []

    for sheet_name, df in raw_dict.items():
        match = re.search(r"(\d+)", sheet_name)
        if match:
            year = match.group(1)
            year = int(year)

            logger.info(f"Processing year: {year}")

            # Apply cleaning pipeline
            df = (
                df.pipe(normalize_column_names)
                .pipe(fix_year_suffixes)
                .pipe(merge_duplicated_columns)
                .pipe(apply_institutional_mapping)
                .pipe(apply_phase_mapping)
                .pipe(apply_gender_mapping)
                .pipe(apply_stone_mapping)
                .pipe(extract_birth_year_and_age, year)
                .pipe(recover_rankings, year)
                .pipe(recover_ipp, year)
                .pipe(clip_indicators)
            )

            df["ano_ref"] = year
            processed_dfs.append(df)

    df_silver = pd.concat(processed_dfs, axis=0, ignore_index=True)
    df_silver = validate_silver_schema(df_silver, SCHEMA)

    settings.silver_dir.mkdir(parents=True, exist_ok=True)
    df_silver.to_csv(settings.silver_file, index=False)
    logger.info(f"Silver layer saved successfully at {settings.silver_file}")


if __name__ == "__main__":
    process_bronze_to_silver()

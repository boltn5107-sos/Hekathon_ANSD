import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "raw"

DATASETS_INFO = {
    "population": {
        "label": "Population",
        "description": "Evolution de la population par region",
        "source": "ANSD - RGPH",
        "indicators": ["Population_Totale", "Population_Urbaine", "Population_Rurale", "Taux_Urbanisation"],
    },
    "demographie": {
        "label": "Demographie",
        "description": "Indicateurs demographiques par region",
        "source": "ANSD - Enquete MICS",
        "indicators": ["Taux_Natalite", "Taux_Mortalite", "Croissance_Naturelle", "Age_Mediane"],
    },
    "education": {
        "label": "Education",
        "description": "Systeme educatif par region",
        "source": "ANSD - Enquete EDUC",
        "indicators": ["Taux_Alphabetisation", "Taux_Scolarisation_Primaire", "Taux_Scolarisation_Secondaire"],
    },
    "sante": {
        "label": "Sante",
        "description": "Indicateurs de sante par region",
        "source": "ANSD - Enquete DHS",
        "indicators": ["Taux_Mortalite_Infantile", "Taux_Couverture_Vaccinale", "Taux_Acces_Eau_Potable"],
    },
    "economie": {
        "label": "Economie",
        "description": "Indicateurs economiques par region",
        "source": "ANSD - INS",
        "indicators": ["PIB_Regional_Milliards_FCFA", "Taux_Chomage", "Taux_Pauvrete", "Nombre_Entreprises"],
    },
}


def get_available_datasets() -> dict:
    return DATASETS_INFO


def load_dataset(name: str) -> pd.DataFrame:
    csv_path = DATA_DIR / f"ansd_{name}.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)
    raise FileNotFoundError(f"Dataset introuvable : {name}")


def load_all_datasets() -> dict[str, pd.DataFrame]:
    datasets = {}
    for name in DATASETS_INFO:
        try:
            datasets[name] = load_dataset(name)
        except FileNotFoundError:
            pass
    return datasets


def get_regions() -> list[str]:
    df = load_dataset("population")
    return sorted(df["Region"].unique().tolist())


def get_years() -> list[int]:
    df = load_dataset("population")
    return sorted(df["Annee"].unique().tolist())


def get_indicator_label(indicator: str) -> str:
    labels = {
        "Population_Totale": "Population totale",
        "Population_Urbaine": "Population urbaine",
        "Population_Rurale": "Population rurale",
        "Taux_Urbanisation": "Taux d'urbanisation (%)",
        "Taux_Natalite": "Taux de natalite (‰)",
        "Taux_Mortalite": "Taux de mortalite (‰)",
        "Croissance_Naturelle": "Croissance naturelle (‰)",
        "Age_Mediane": "Age mediane (ans)",
        "Dependance_Jeunes": "Taux de dependance jeunes (%)",
        "Taux_Alphabetisation": "Taux d'alphabetisation (%)",
        "Taux_Scolarisation_Primaire": "Scolarisation primaire (%)",
        "Taux_Scolarisation_Secondaire": "Scolarisation secondaire (%)",
        "Taux_Analphabetisme_Femmes": "Analphabetisme femmes (%)",
        "Taux_Analphabetisme_Hommes": "Analphabetisme hommes (%)",
        "Nombre_Ecoles": "Nombre d'ecoles",
        "Taux_Mortalite_Infantile": "Mortalite infantile (‰)",
        "Taux_Mortalite_Maternelle": "Mortalite maternelle (pour 100 000)",
        "Taux_Couverture_Vaccinale": "Couverture vaccinale (%)",
        "Nombre_Infirmeries": "Nombre d'infirmeries",
        "Nombre_Centres_Sante": "Nombre de centres de sante",
        "Taux_Acces_Eau_Potable": "Acces eau potable (%)",
        "Taux_Acces_Assainissement": "Acces assainissement (%)",
        "PIB_Regional_Milliards_FCFA": "PIB regional (milliards FCFA)",
        "Taux_Chomage": "Taux de chomage (%)",
        "Taux_Pauvrete": "Taux de pauvrete (%)",
        "Nombre_Entreprises": "Nombre d'entreprises",
        "Production_Agricole_Tonnes": "Production agricole (tonnes)",
    }
    return labels.get(indicator, indicator)


def filter_data(dataset_name: str, regions: list[str] = None, years: list[int] = None) -> pd.DataFrame:
    df = load_dataset(dataset_name)
    if regions:
        df = df[df["Region"].isin(regions)]
    if years:
        df = df[df["Annee"].isin(years)]
    return df

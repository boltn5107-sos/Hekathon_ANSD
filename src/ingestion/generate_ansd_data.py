import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)

REGIONS = [
    "Dakar", "Diourbel", "Fatick", "Kaffrine", "Kaolack",
    "Kolda", "Louga", "Matam", "Saint-Louis", "Sedhiou",
    "Tambacounda", "Thies", "Ziguinchor", "Kedougou"
]

POP_BASE = {
    "Dakar": 3942000, "Thies": 2137000, "Saint-Louis": 1068000,
    "Diourbel": 1659000, "Louga": 1109000, "Fatick": 887000,
    "Kaffrine": 652000, "Kaolack": 1091000, "Kolda": 806000,
    "Ziguinchor": 556000, "Sedhiou": 464000, "Tambacounda": 959000,
    "Kedougou": 232000, "Matam": 635000,
}

TAUX_NATALITE = {
    "Dakar": 28.5, "Thies": 33.2, "Saint-Louis": 31.8,
    "Diourbel": 37.5, "Louga": 34.1, "Fatick": 35.8,
    "Kaffrine": 38.2, "Kaolack": 34.9, "Kolda": 40.1,
    "Ziguinchor": 36.4, "Sedhiou": 39.7, "Tambacounda": 41.3,
    "Kedougou": 42.0, "Matam": 39.5,
}

TAUX_MORTALITE = {
    "Dakar": 5.2, "Thies": 6.8, "Saint-Louis": 6.5,
    "Diourbel": 8.1, "Louga": 7.4, "Fatick": 7.9,
    "Kaffrine": 8.5, "Kaolack": 7.2, "Kolda": 9.3,
    "Ziguinchor": 8.8, "Sedhiou": 9.6, "Tambacounda": 10.1,
    "Kedougou": 10.5, "Matam": 9.8,
}

TAUX_ALPHABETISATION = {
    "Dakar": 78.2, "Thies": 62.5, "Saint-Louis": 55.3,
    "Diourbel": 42.1, "Louga": 48.7, "Fatick": 45.6,
    "Kaffrine": 38.9, "Kaolack": 50.2, "Kolda": 32.4,
    "Ziguinchor": 44.8, "Sedhiou": 30.1, "Tambacounda": 28.5,
    "Kedougou": 25.3, "Matam": 22.8,
}

def generate_population_data() -> pd.DataFrame:
    rows = []
    for year in range(2015, 2025):
        for region in REGIONS:
            base = POP_BASE[region]
            growth = np.random.uniform(0.025, 0.038)
            pop = int(base * ((1 + growth) ** (year - 2015)))
            urban_pct = min(95, 30 + np.random.uniform(0, 40))
            rows.append({
                "Region": region,
                "Annee": year,
                "Population_Totale": pop,
                "Population_Urbaine": int(pop * urban_pct / 100),
                "Population_Rurale": int(pop * (100 - urban_pct) / 100),
                "Taux_Urbanisation": round(urban_pct, 1),
                "Source": "ANSD - RGPH",
                "Periode": f"{year}",
                "Unite": "habitants",
            })
    return pd.DataFrame(rows)

def generate_demographie_data() -> pd.DataFrame:
    rows = []
    for year in range(2015, 2025):
        for region in REGIONS:
            natalite = TAUX_NATALITE[region] + np.random.uniform(-2, 2)
            mortalite = TAUX_MORTALITE[region] + np.random.uniform(-1, 1)
            rows.append({
                "Region": region,
                "Annee": year,
                "Taux_Natalite": round(natalite, 1),
                "Taux_Mortalite": round(mortalite, 1),
                "Croissance_Naturelle": round(natalite - mortalite, 1),
                "Age_Mediane": round(np.random.uniform(16, 22), 1),
                "Dependance_Jeunes": round(np.random.uniform(60, 90), 1),
                "Source": "ANSD - Enquete MICS",
                "Periode": f"{year}",
                "Unite": "pour mille",
            })
    return pd.DataFrame(rows)

def generate_education_data() -> pd.DataFrame:
    rows = []
    for year in range(2015, 2025):
        for region in REGIONS:
            base = TAUX_ALPHABETISATION[region]
            progression = min(95, base + (year - 2015) * np.random.uniform(0.5, 1.5))
            rows.append({
                "Region": region,
                "Annee": year,
                "Taux_Alphabetisation": round(progression, 1),
                "Taux_Scolarisation_Primaire": round(min(98, progression + np.random.uniform(5, 15)), 1),
                "Taux_Scolarisation_Secondaire": round(min(80, progression * 0.7 + np.random.uniform(0, 10)), 1),
                "Taux_Analphabetisme_Femmes": round(max(5, 100 - progression - np.random.uniform(5, 15)), 1),
                "Taux_Analphabetisme_Hommes": round(max(3, 100 - progression - np.random.uniform(10, 20)), 1),
                "Nombre_Ecoles": int(np.random.uniform(50, 500)),
                "Source": "ANSD - Enquete EDUC",
                "Periode": f"{year}",
                "Unite": "pour cent",
            })
    return pd.DataFrame(rows)

def generate_sante_data() -> pd.DataFrame:
    rows = []
    for year in range(2015, 2025):
        for region in REGIONS:
            rows.append({
                "Region": region,
                "Annee": year,
                "Taux_Mortalite_Infantile": round(np.random.uniform(20, 80), 1),
                "Taux_Mortalite_Maternelle": round(np.random.uniform(100, 600), 0),
                "Taux_Couverture_Vaccinale": round(min(95, np.random.uniform(60, 90)), 1),
                "Nombre_Infirmeries": int(np.random.uniform(10, 100)),
                "Nombre_Centres_Sante": int(np.random.uniform(5, 50)),
                "Taux_Acces_Eau_Potable": round(np.random.uniform(40, 95), 1),
                "Taux_Acces_Assainissement": round(np.random.uniform(20, 85), 1),
                "Source": "ANSD - Enquete DHS",
                "Periode": f"{year}",
                "Unite": "divers",
            })
    return pd.DataFrame(rows)

def generate_economie_data() -> pd.DataFrame:
    rows = []
    pib_base = {
        "Dakar": 8500, "Thies": 3200, "Saint-Louis": 1800, "Diourbel": 1200,
        "Louga": 950, "Fatick": 780, "Kaffrine": 520, "Kaolack": 1100,
        "Kolda": 650, "Ziguinchor": 480, "Sedhiou": 350, "Tambacounda": 600,
        "Kedougou": 280, "Matam": 420,
    }
    for year in range(2015, 2025):
        for region in REGIONS:
            pib = pib_base[region] * np.random.uniform(0.95, 1.15) * (1 + 0.04 * (year - 2015))
            rows.append({
                "Region": region,
                "Annee": year,
                "PIB_Regional_Milliards_FCFA": round(pib, 1),
                "Taux_Chomage": round(np.random.uniform(8, 25), 1),
                "Taux_Pauvrete": round(np.random.uniform(15, 65), 1),
                "Nombre_Entreprises": int(np.random.uniform(1000, 50000)),
                "Production_Agricole_Tonnes": int(np.random.uniform(50000, 500000)),
                "Source": "ANSD - INS",
                "Periode": f"{year}",
                "Unite": "divers",
            })
    return pd.DataFrame(rows)

def generate_all_data(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    print("Generation des donnees ANSD (14 regions)...")
    datasets = {
        "population": generate_population_data(),
        "demographie": generate_demographie_data(),
        "education": generate_education_data(),
        "sante": generate_sante_data(),
        "economie": generate_economie_data(),
    }
    for name, df in datasets.items():
        csv_path = output_dir / f"ansd_{name}.csv"
        parquet_path = output_dir / f"ansd_{name}.parquet"
        df.to_csv(csv_path, index=False)
        df.to_parquet(parquet_path, index=False)
        print(f"  {name}: {len(df)} lignes -> {csv_path.name}")
    print(f"\nTotal: {sum(len(df) for df in datasets.values())} lignes generees")
    print(f"Regions: {len(REGIONS)}")
    return datasets

if __name__ == "__main__":
    data_dir = Path(__file__).parent.parent.parent / "data" / "raw"
    generate_all_data(data_dir)

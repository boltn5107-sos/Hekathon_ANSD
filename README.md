# SunuData IA

**« Transformer les donnees du Senegal en decisions eclairees. »**

Plateforme intelligente de valorisation, exploration, visualisation et analyse des donnees statistiques publiques du Senegal, principalement issues de l'ANSD.

## Fonctionnalites

| Fonctionnalite | Description |
|---|---|
| **Data Explorer** | Explorez les jeux de donnees ANSD par region, periode et indicateur |
| **Dashboard National** | Vue d'ensemble des indicateurs cles avec score de qualite |
| **Carte Interactive** | Visualisation geographique des indicateurs sur la carte du Senegal |
| **Fiche Territoriale** | Profil complet d'une region avec radar et evolutions |
| **Comparateur** | Comparez les indicateurs entre deux regions |
| **Assistant IA** | Questions en langage naturel sur les donnees |
| **Rapports** | Generation automatique de rapports Markdown/CSV |

## Jeux de donnees

| Dataset | Source | Indicateurs |
|---|---|---|
| Population | ANSD - RGPH | Population totale, urbaine, rurale, taux d'urbanisation |
| Demographie | ANSD - MICS | Taux de natalite, mortalite, croissance naturelle |
| Education | ANSD - EDUC | Alphabetisation, scolarisation primaire/secondaire |
| Sante | ANSD - DHS | Mortalite infantile, vaccinale, eau potable |
| Economie | ANSD - INS | PIB regional, chomage, pauvrete, entreprises |

## Structure du projet

```
SunuData/
├── app.py                              # Page d'accueil
├── src/
│   ├── ingestion/
│   │   ├── data_loader.py              # Chargement et filtrage des donnees
│   │   └── generate_ansd_data.py       # Generation de donnees exemples
│   ├── cleaning/
│   │   └── pipeline.py                 # Nettoyage et validation
│   ├── analysis/
│   │   └── territory.py                # Profils et comparaisons territoriales
│   ├── visualization/
│   │   └── charts.py                   # Graphiques Plotly
│   ├── geospatial/
│   │   └── senegal_map.py              # Carte du Senegal (choropleth + markers)
│   └── ai/
│       └── assistant.py                # Assistant IA en langage naturel
├── pages/
│   ├── 1_Data_Explorer.py             # Exploration des donnees
│   ├── 2_Dashboard.py                 # Dashboard national
│   ├── 3_Carte_Senegal.py             # Carte interactive
│   ├── 4_Comparateur.py               # Comparaison territoriale
│   ├── 5_Assistant_IA.py             # Assistant IA
│   ├── 6_Fiche_Territoriale.py        # Fiche regionale
│   └── 7_Rapports.py                  # Generateur de rapports
├── data/
│   └── raw/                            # CSV et Parquet
├── tests/                              # Tests unitaires
├── requirements.txt
├── Dockerfile
└── README.md
```

## Installation

```bash
# 1. Cloner
git clone <url>
cd SunuData

# 2. Installer les dependances
pip install -r requirements.txt

# 3. Generer les donnees exemples
python src/ingestion/generate_ansd_data.py

# 4. Lancer
streamlit run app.py
```

## Technologies

- **Python** + **Streamlit** : Interface web
- **Pandas** + **NumPy** : Manipulation de donnees
- **Plotly** : Visualisations interactives
- **GeoPandas** : Donnees geospatiales
- **Pydantic** : Validation des schemas

## Tests

```bash
python -m pytest tests/ -v
```

## Sources

- ANSD (Agence Nationale de la Statistique et de la Demographie)
- Open Data Senegal
- Stats Senegal

## Regles fondamentales

1. **Fiabilite** — Les statistiques proviennent de sources identifiables
2. **Traabilite** — Chaque resultat est lie a sa source
3. **Transparence** — Donnee officielle vs interpretation IA distinguees
4. **Pas d'hallucination** — L'IA nejamais invente de chiffres
5. **Reproductibilite** — Analyses reproduisables avec les memes parametres

## License

Projet open source — Hackathon 72h

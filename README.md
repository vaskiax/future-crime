# Future Crime - Predictive Pipeline for Criminal Activity in Colombia

A predictive pipeline to forecast criminal activity in Colombia for 2025 based on historical data up to 2024.

## Core Hypothesis

High-impact arrests ("Capturas") and previous crime trends predict future spikes in Extortion and Threats.

## Project Structure

```
future-crime/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration and constants
│   ├── etl.py             # ETL pipeline for data integration
│   ├── feature_engineering.py  # Feature generation (to be implemented)
│   └── train.py           # Model training and forecasting (to be implemented)
├── data/                  # Data files directory
│   ├── amenazas.xlsx      # Threats dataset
│   ├── extorsion.xlsx     # Extortion dataset
│   ├── autos.xlsx         # Car theft dataset
│   ├── motos.xlsx         # Motorcycle theft dataset
│   ├── personas.xlsx      # Personal theft dataset
│   └── capturas.csv       # Captures/Arrests dataset
├── outputs/               # Model outputs, predictions, visualizations
├── notebooks/            # Jupyter notebooks for exploration
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore patterns
└── README.md             # This file
```

## Data Sources

All datasets share common keys:
- `CODIGO DANE`: Location ID (Municipality code)
- `FECHA HECHO`: Date of the crime/event
- `CANTIDAD`: Count of incidents

### Datasets

1. **Threats** (`amenazas.xlsx`): Threat incidents
2. **Extortion** (`extorsion.xlsx`): Extortion incidents
3. **Car Theft** (`autos.xlsx`): Car theft incidents
4. **Motorcycle Theft** (`motos.xlsx`): Motorcycle theft incidents
5. **Personal Theft** (`personas.xlsx`): Personal theft incidents
6. **Captures** (`capturas.csv`): Arrests with descriptions of criminal conduct

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### ETL Pipeline

To run the data integration pipeline:

```python
from src.etl import CrimeDataIntegrator

# Initialize and run ETL
integrator = CrimeDataIntegrator()
master_df = integrator.run()

# The master_df contains aggregated monthly data by location
# Columns: location_id, date, departamento, municipio,
#          count_threats, count_extortion, count_car_theft,
#          count_moto_theft, count_personal_theft,
#          count_captures, count_high_impact_captures
```

### Data Exploration

Use the Jupyter notebook for comprehensive data exploration:

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

The notebook includes:
- ETL pipeline execution
- Data quality checks
- Time series visualizations
- Geographic analysis
- Correlation analysis
- Recent trends analysis (2020-2024)

## Methodology

1. **Data Integration**: Load and standardize all 6 datasets
2. **High-Impact Filtering**: Identify high-impact captures based on crime type keywords
3. **Aggregation**: Group by month-end and location, sum counts
4. **Merging**: Outer join all datasets on `[date, location_id]`
5. **Feature Engineering**: Create lags, rolling means, and target variables (to be implemented)
6. **Modeling**: Train XGBoost models to predict Threats and Extortion (to be implemented)

## Capture Categories

The ETL pipeline creates **30 specific capture categories** as independent regressor variables:

### Main Categories (by Penal Code Article):
- **count_captures_homicidio**: Homicidio (Art. 103-105)
- **count_captures_hurto_personas**: Hurto a personas (Art. 239)
- **count_captures_hurto_comercial**: Hurto entidades comerciales
- **count_captures_hurto_motocicletas**: Hurto de motocicletas
- **count_captures_narcotrafico**: Tráfico de estupefacientes (Art. 376)
- **count_captures_armas_fuego**: Armas de fuego (Art. 365)
- **count_captures_extorsion**: Extorsión (Art. 244)
- **count_captures_concierto_delincuencia**: Concierto para delinquir (Art. 340)
- **count_captures_lesiones**: Lesiones personales (Art. 111)

### Additional Categories:
- Violencia intrafamiliar, violencia contra servidor público
- Falsificación de documentos, receptación, fuga de presos
- Delitos sexuales, explotación minera, fraude
- Categorías fallback para casos no clasificados específicamente

## High-Impact Crimes

The following keywords are used to identify high-impact captures:
- HOMICIDIO
- CONCIERTO PARA DELINQUIR
- EXTORSION
- SECUESTRO
- TERRORISMO
- NARCOTRAFICO
- LAVADO DE ACTIVOS

## Data Quality Summary ✅

The ETL pipeline produces a comprehensive dataset with:
- **46,272 location-month combinations** (2010-2025)
- **1,583 unique municipalities** with complete metadata
- **30 columns**: location_id, date, departamento, municipio, + 2 targets + 21 capture categories + 5 crime types
- **0 missing values** in any column
- **Complete geographic coverage** for predictive modeling
- **21 specific capture categories** as independent regressor variables
- **30 specific capture categories** as independent regressor variables

## Results Summary

### ✅ Completed Tasks:
- **ETL Pipeline**: Fully functional with 0 missing values
- **Data Integration**: 570K+ crime records aggregated by location and month
- **Capture Categorization**: 21 specific categories (homicidio, narcotráfico, hurto, etc.)
- **Geographic Coverage**: Complete metadata for all 1,583 municipalities
- **Data Exploration**: Comprehensive analysis with visualizations

### 📊 Key Statistics:
- **Total Captures**: 570,670 across all categories
- **Top Category**: Narcotráfico (244,175 captures)
- **Date Range**: January 2010 - October 2025
- **Locations**: 1,583 municipalities with geographic data

### 📁 Generated Files:
- `outputs/master_dataframe_with_capture_categories.csv` - Complete dataset
- `outputs/model_ready_dataset.csv` - Dataset for modeling
- `outputs/simple_glossary.md` - Complete variable documentation
- Multiple visualization files (correlation matrices, time series, etc.)

## Next Steps

- [x] ETL Pipeline (config.py, etl.py) - **COMPLETED** ✅
- [x] Data Exploration (01_data_exploration.ipynb) - **COMPLETED** ✅
- [ ] Feature Engineering (feature_engineering.py)
- [ ] Model Training (train.py)
- [ ] Forecast Generation for 2025

## License

This project is for research and analysis purposes.


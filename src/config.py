"""
Configuration file for Crime Prediction Pipeline.

Defines file paths, column mappings, and high-impact crime keywords.
"""

import os
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent

# Data directory
DATA_DIR = PROJECT_ROOT / 'data'

# Output directory
OUTPUT_DIR = PROJECT_ROOT / 'outputs'

# Data file paths
DATA_FILES = {
    'threats': DATA_DIR / 'amenazas.xlsx',
    'extortion': DATA_DIR / 'extorsion.xlsx',
    'car_theft': DATA_DIR / 'autos.xlsx',
    'moto_theft': DATA_DIR / 'motos.xlsx',
    'personal_theft': DATA_DIR / 'personas.xlsx',
    'captures': DATA_DIR / 'capturas.csv'
}

# Column name mappings (original -> standardized)
COLUMN_MAPPINGS = {
    'FECHA HECHO': 'date',
    'CODIGO DANE': 'location_id',
    'CANTIDAD': 'count',
    'DEPARTAMENTO': 'departamento',
    'MUNICIPIO': 'municipio',
    'DESCRIPCION CONDUCTA CAPTURA': 'descripcion_captura',
    'ARMAS MEDIOS': 'armas_medios'
}

# High-impact crime keywords for filtering captures
# These keywords will be used to identify high-impact arrests
HIGH_IMPACT_KEYWORDS = [
    'HOMICIDIO',
    'CONCIERTO PARA DELINQUIR',
    'EXTORSION',
    'SECUESTRO',
    'TERRORISMO',
    'NARCOTRAFICO',
    'LAVADO DE ACTIVOS'
]

# Capture categories based on Colombian Penal Code articles
# Each category will become a separate column in the master dataframe
CAPTURE_CATEGORIES = {
    # Homicidio y lesiones
    'homicidio': [
        'ARTÍCULO 103. HOMICIDIO',
        'ARTÍCULO 104. HOMICIDIO',
        'ARTÍCULO 105. HOMICIDIO'
    ],

    # Hurto y robo (consolidado)
    'hurto_personas': [
        'ARTÍCULO 239. HURTO PERSONAS'
    ],
    'hurto_comercial': [
        'ARTÍCULO 239. HURTO ENTIDADES COMERCIALES'
    ],
    'hurto_residencias': [
        'ARTÍCULO 239. HURTO RESIDENCIAS'
    ],
    'hurto_vehiculos': [
        'ARTÍCULO 239. HURTO MOTOCICLETAS',
        'ARTÍCULO 239. HURTO AUTOMOTORES'
    ],

    # Drogas y narcotráfico
    'narcotrafico': [
        'ARTÍCULO 376. TRÁFICO, FABRICACIÓN O PORTE DE ESTUPEFACIENTES'
    ],

    # Armas
    'armas_fuego': [
        'ARTÍCULO 365. FABRICACIÓN, TRÁFICO, PORTE O TENENCIA DE ARMAS DE FUEGO,ACCESORIOS, PARTES O MUNICIONES'
    ],

    # Extorsión y amenazas
    'extorsion': [
        'ARTÍCULO 244. EXTORSIÓN'
    ],
    'amenazas': [
        'ARTÍCULO 347. AMENAZAS'
    ],

    # Concierto para delinquir
    'concierto_delincuencia': [
        'ARTÍCULO 340. CONCIERTO PARA DELINQUIR'
    ],

    # Lesiones
    'lesiones': [
        'ARTÍCULO 111. LESIONES PERSONALES'
    ],

    # Violencia intrafamiliar
    'violencia_intrafamiliar': [
        'ARTÍCULO 229. VIOLENCIA INTRAFAMILIAR'
    ],

    # Delitos contra funcionarios
    'violencia_servidor_publico': [
        'ARTÍCULO 429. VIOLENCIA CONTRA SERVIDOR PÚBLICO'
    ],

    # Falsificación de documentos
    'documento_falso': [
        'ARTÍCULO 291. USO DE DOCUMENTO FALSO'
    ],

    # Receptación
    'receptacion': [
        'ARTÍCULO 447. RECEPTACIÓN'
    ],

    # Fuga de presos
    'fuga_preso': [
        'ARTÍCULO 448. FUGA DE PRESOS'
    ],

    # Daño en bien ajeno
    'dano_bien_ajeno': [
        'ARTÍCULO 265. DAÑO EN BIEN AJENO'
    ],

    # Delitos sexuales
    'delitos_sexuales': [
        'ARTÍCULO 208. ACCESO CARNAL ABUSIVO CON MENOR DE 14 AÑOS',
        'ARTÍCULO 209. ACTOS SEXUALES CON MENOR DE 14 AÑOS'
    ],

    # Explotación minera
    'explotacion_minera': [
        'ARTÍCULO 332. EXPLOTACIÓN ILÍCITA DE YACIMIENTO MINERO Y OTROS MATERIALES'
    ],

    # Fraude
    'fraude': [
        'ARTÍCULO 454. FRAUDE A RESOLUCIÓN JUDICIAL O ADMINISTRATIVA DE POLICÍA'
    ],

    # Secuestro
    'secuestro': []
}

# Fallback categories are now merged with main categories
CAPTURE_FALLBACK_CATEGORIES = {}

# Date parsing formats to try (in order of preference)
DATE_FORMATS = [
    '%d/%m/%Y',
    '%Y-%m-%d',
    '%d-%m-%Y',
    '%Y/%m/%d',
    '%m/%d/%Y'
]


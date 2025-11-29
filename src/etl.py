"""
ETL Pipeline for Crime Data Integration.

This module contains the CrimeDataIntegrator class that loads, standardizes,
filters, aggregates, and merges crime datasets.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional
import warnings

from src.config import (
    DATA_FILES,
    COLUMN_MAPPINGS,
    HIGH_IMPACT_KEYWORDS,
    DATE_FORMATS,
    CAPTURE_CATEGORIES,
    CAPTURE_FALLBACK_CATEGORIES
)

warnings.filterwarnings('ignore')


class CrimeDataIntegrator:
    """
    Integrates multiple crime datasets into a single master DataFrame.
    
    Performs:
    - Data loading and standardization
    - High-impact capture filtering
    - Monthly aggregation by location
    - Outer join merging of all datasets
    """
    
    def __init__(self):
        """Initialize the integrator with configuration."""
        self.data_files = DATA_FILES
        self.column_mappings = COLUMN_MAPPINGS
        self.high_impact_keywords = HIGH_IMPACT_KEYWORDS
        self.date_formats = DATE_FORMATS
        self.capture_categories = CAPTURE_CATEGORIES
        self.capture_fallback_categories = CAPTURE_FALLBACK_CATEGORIES

        # Store loaded datasets
        self.datasets: Dict[str, pd.DataFrame] = {}
        self.master_df: Optional[pd.DataFrame] = None
        
    def _parse_date(self, date_series: pd.Series) -> pd.Series:
        """
        Parse date column trying multiple formats.
        
        Args:
            date_series: Series containing date strings
            
        Returns:
            Series with parsed datetime objects
        """
        date_series = date_series.astype(str)
        
        for fmt in self.date_formats:
            try:
                parsed = pd.to_datetime(date_series, format=fmt, errors='coerce')
                if parsed.notna().sum() > 0:
                    return parsed
            except:
                continue
        
        # Fallback to pandas default parsing
        return pd.to_datetime(date_series, errors='coerce')
    
    def _standardize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Standardize column names according to mappings.
        Uses case-insensitive and whitespace-tolerant matching.
        
        Args:
            df: DataFrame with original column names
            
        Returns:
            DataFrame with standardized column names
        """
        df = df.copy()
        
        # Create a case-insensitive and whitespace-tolerant mapping
        df_columns_lower = {col.lower().strip(): col for col in df.columns}
        mapping_lower = {k.lower().strip(): v for k, v in self.column_mappings.items()}
        
        rename_dict = {}
        for orig_key, std_key in self.column_mappings.items():
            orig_lower = orig_key.lower().strip()
            if orig_lower in df_columns_lower:
                rename_dict[df_columns_lower[orig_lower]] = std_key
        
        df = df.rename(columns=rename_dict)
        
        return df
    
    def load_all_datasets(self) -> Dict[str, pd.DataFrame]:
        """
        Load all crime datasets from files.
        
        Returns:
            Dictionary mapping dataset names to DataFrames
        """
        print("Loading datasets...")
        
        # Load Excel files
        excel_files = {
            'threats': 'threats',
            'extortion': 'extortion',
            'car_theft': 'car_theft',
            'moto_theft': 'moto_theft',
            'personal_theft': 'personal_theft'
        }
        
        for file_key, dataset_name in excel_files.items():
            file_path = self.data_files[file_key]
            print(f"  Loading {dataset_name} from {file_path.name}...")
            
            try:
                df = pd.read_excel(file_path, engine='openpyxl')
                
                # Debug: Print actual columns
                print(f"    Actual columns: {list(df.columns)}")
                
                df = self._standardize_columns(df)
                
                # Debug: Print after standardization
                print(f"    After standardization: {list(df.columns)}")
                
                # Convert date to datetime
                if 'date' in df.columns:
                    df['date'] = self._parse_date(df['date'])
                else:
                    print(f"    WARNING: 'date' column not found after standardization!")
                
                # Convert location_id to string
                if 'location_id' in df.columns:
                    df['location_id'] = df['location_id'].astype(str)
                else:
                    print(f"    WARNING: 'location_id' column not found after standardization!")
                
                # Ensure count column exists and is numeric
                if 'count' in df.columns:
                    df['count'] = pd.to_numeric(df['count'], errors='coerce').fillna(0)
                else:
                    df['count'] = 0
                
                self.datasets[dataset_name] = df
                print(f"    Loaded {len(df)} rows\n")
                
            except Exception as e:
                print(f"    Error loading {dataset_name}: {e}")
                self.datasets[dataset_name] = pd.DataFrame()
        
        # Load CSV file (captures)
        print(f"  Loading captures from {self.data_files['captures'].name}...")
        try:
            df = pd.read_csv(self.data_files['captures'], encoding='utf-8')
            
            # Debug: Print actual columns
            print(f"    Actual columns: {list(df.columns)}")
            
            df = self._standardize_columns(df)
            
            # Debug: Print after standardization
            print(f"    After standardization: {list(df.columns)}")
            
            # Convert date to datetime
            if 'date' in df.columns:
                df['date'] = self._parse_date(df['date'])
            else:
                print(f"    WARNING: 'date' column not found after standardization!")
            
            # Convert location_id to string
            if 'location_id' in df.columns:
                df['location_id'] = df['location_id'].astype(str)
            else:
                print(f"    WARNING: 'location_id' column not found after standardization!")
            
            # Ensure count column exists and is numeric
            if 'count' in df.columns:
                df['count'] = pd.to_numeric(df['count'], errors='coerce').fillna(0)
            else:
                df['count'] = 0
            
            self.datasets['captures'] = df
            print(f"    Loaded {len(df)} rows\n")
            
        except Exception as e:
            print(f"    Error loading captures: {e}")
            self.datasets['captures'] = pd.DataFrame()
        
        print(f"Successfully loaded {len(self.datasets)} datasets\n")
        return self.datasets
    
    def filter_high_impact_captures(self) -> pd.DataFrame:
        """
        Filter captures dataset to identify high-impact arrests and categorize by type.
        Creates separate columns for each capture category.

        Returns:
            DataFrame with high_impact_capture boolean column and category columns
        """
        if 'captures' not in self.datasets:
            print("Warning: Captures dataset not loaded")
            return pd.DataFrame()

        df = self.datasets['captures'].copy()

        if 'descripcion_captura' not in df.columns:
            print("Warning: descripcion_captura column not found")
            df['high_impact_capture'] = False
            return df

        print("Categorizing captures by type...")

        # Convert descriptions to string and uppercase for matching
        descriptions = df['descripcion_captura'].astype(str)

        # Initialize category columns
        for category in self.capture_categories.keys():
            df[f'capture_{category}'] = 0

        # Match specific articles first
        for category, articles in self.capture_categories.items():
            mask = pd.Series([False] * len(df))
            for article in articles:
                mask = mask | descriptions.str.contains(article, na=False, regex=False)
            df[f'capture_{category}'] = mask.astype(int)

        # Apply fallback patterns to expand categories (merge "otros" with main categories)
        fallback_patterns = {
            'homicidio': ['HOMICIDIO'],
            'hurto_personas': ['HURTO.*PERSONAS', 'HURTO'],
            'narcotrafico': ['TRÁFICO.*ESTUPEFACIENTES', 'NARCOTRÁFICO', 'DROGAS'],
            'armas_fuego': ['ARMAS.*FUEGO', 'FÁBRICACIÓN.*ARMAS', 'PORTE.*ARMAS'],
            'extorsion': ['EXTORSION', 'EXTORSIÓN'],
            'amenazas': ['AMENAZAS', 'AMENAZA'],
            'concierto_delincuencia': ['CONCIERTO.*DELINQUIR'],
            'secuestro': ['SECUESTRO'],
            'lesiones': ['LESIONES']
        }

        for category, patterns in fallback_patterns.items():
            if f'capture_{category}' in df.columns:
                mask = pd.Series([False] * len(df))
                for pattern in patterns:
                    mask = mask | descriptions.str.contains(pattern, na=False, case=False, regex=True)
                # Merge with existing category (OR operation)
                df[f'capture_{category}'] = (df[f'capture_{category}'] | mask).astype(int)

        # Create boolean column for high-impact captures
        print("Filtering high-impact captures...")
        desc_upper = descriptions.str.upper()

        high_impact_mask = pd.Series([False] * len(df))
        for keyword in self.high_impact_keywords:
            high_impact_mask = high_impact_mask | desc_upper.str.contains(keyword, na=False)

        df['high_impact_capture'] = high_impact_mask

        # Count high-impact captures
        high_impact_count = high_impact_mask.sum()
        print(f"  Found {high_impact_count} high-impact captures out of {len(df)} total")

        # Summary of categories
        category_cols = [col for col in df.columns if col.startswith('capture_')]
        print(f"  Created {len(category_cols)} capture category columns:")
        for col in category_cols:
            count = df[col].sum()
            if count > 0:
                pct = count / len(df) * 100
                print(".1f")

        self.datasets['captures'] = df
        return df
    
    def aggregate_by_month_location(self, df: pd.DataFrame, crime_type: str) -> pd.DataFrame:
        """
        Aggregate data by month-end and location.
        Preserves location metadata (departamento, municipio) if available.
        
        Args:
            df: Input DataFrame
            crime_type: Name of the crime type (for column naming)
            
        Returns:
            Aggregated DataFrame with columns [date, location_id, count_<crime_type>, ...]
        """
        if df.empty:
            return pd.DataFrame(columns=['date', 'location_id', f'count_{crime_type}'])
        
        # Ensure required columns exist
        required_cols = ['date', 'location_id', 'count']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            print(f"Warning: Missing columns {missing_cols} in {crime_type} dataset")
            return pd.DataFrame(columns=['date', 'location_id', f'count_{crime_type}'])
        
        # Remove rows with missing date or location_id
        df_clean = df[df['date'].notna() & df['location_id'].notna()].copy()
        
        if df_clean.empty:
            return pd.DataFrame(columns=['date', 'location_id', f'count_{crime_type}'])
        
        # Preserve location metadata (departamento, municipio) if available
        location_cols = ['departamento', 'municipio']
        available_location_cols = [col for col in location_cols if col in df_clean.columns]
        
        # Set date as index for resampling
        df_clean = df_clean.set_index('date')
        
        # Group by location_id and resample to month-end, then sum
        agg_dict = {'count': 'sum'}
        
        # For location metadata, take the first value (should be consistent per location_id)
        for col in available_location_cols:
            agg_dict[col] = 'first'
        
        aggregated = (
            df_clean.groupby('location_id')
            .resample('M')
            .agg(agg_dict)
            .reset_index()
        )
        
        # Rename count column
        aggregated = aggregated.rename(columns={'count': f'count_{crime_type}'})
        
        return aggregated
    
    def merge_datasets(self) -> pd.DataFrame:
        """
        Merge all aggregated datasets using outer join on [date, location_id].
        Ensures location metadata (departamento, municipio) is propagated from any available source.

        Returns:
            Master DataFrame with all crime counts
        """
        print("Aggregating and merging datasets...")

        # Aggregate each dataset
        aggregated_dfs = {}

        crime_types = {
            'threats': 'threats',
            'extortion': 'extortion',
            'car_theft': 'car_theft',
            'moto_theft': 'moto_theft',
            'personal_theft': 'personal_theft'
        }

        for dataset_name, crime_type in crime_types.items():
            if dataset_name in self.datasets:
                print(f"  Aggregating {crime_type}...")
                agg_df = self.aggregate_by_month_location(
                    self.datasets[dataset_name],
                    crime_type
                )
                if not agg_df.empty:
                    aggregated_dfs[crime_type] = agg_df
                    print(f"    {len(agg_df)} location-month combinations")

        # Handle captures separately (only category-specific captures)
        if 'captures' in self.datasets and not self.datasets['captures'].empty:
            captures_df = self.datasets['captures'].copy()

            # Aggregate each capture category (skip general captures and high-impact)
            capture_category_cols = [col for col in captures_df.columns if col.startswith('capture_')]
            print(f"  Aggregating {len(capture_category_cols)} capture categories...")

            for category_col in capture_category_cols:
                category_name = category_col.replace('capture_', '')
                category_df = captures_df[captures_df[category_col] > 0].copy()
                if not category_df.empty:
                    category_agg = self.aggregate_by_month_location(category_df, f'captures_{category_name}')
                    if not category_agg.empty:
                        aggregated_dfs[f'captures_{category_name}'] = category_agg
                        count = category_df[category_col].sum()
                        print(f"    {category_name}: {len(category_agg)} combinations, {count:,} total")

        if not aggregated_dfs:
            print("Warning: No datasets to merge")
            return pd.DataFrame()

        print("\nMerging datasets...")

        # Step 1: Create a comprehensive location-date grid
        # Collect all unique location-date combinations from all datasets
        # Filter out invalid location_ids (empty strings, '0', etc.)
        all_combinations = set()

        for agg_df in aggregated_dfs.values():
            # Filter out invalid location_ids
            valid_df = agg_df[agg_df['location_id'].notna() & (agg_df['location_id'] != '') & (agg_df['location_id'] != '0')]
            combinations = set(zip(valid_df['location_id'], valid_df['date']))
            all_combinations.update(combinations)

        # Convert to DataFrame
        master_df = pd.DataFrame(
            list(all_combinations),
            columns=['location_id', 'date']
        )

        print(f"  Created base grid with {len(master_df)} location-date combinations")

        # Step 2: Create location metadata mapping
        # Collect departamento/municipio from ALL datasets that have this info
        location_metadata = {}

        # First, collect from all original datasets (before aggregation)
        for dataset_name, df in self.datasets.items():
            if 'departamento' in df.columns and 'municipio' in df.columns:
                for _, row in df.iterrows():
                    if pd.notna(row['departamento']):  # Solo requiere departamento válido
                        key = row['location_id']
                        location_metadata[key] = {
                            'departamento': row['departamento'],
                            'municipio': row['municipio'] if pd.notna(row['municipio']) else None
                        }

        print(f"  Collected metadata for {len(location_metadata)} locations from raw datasets")

        # Step 3: Add location metadata to master dataframe
        master_df['departamento'] = master_df['location_id'].map(
            lambda x: location_metadata.get(x, {}).get('departamento')
        )
        master_df['municipio'] = master_df['location_id'].map(
            lambda x: location_metadata.get(x, {}).get('municipio')
        )

        # Fill missing municipios with department name + " (Unknown)" for locations that have departamento
        master_df.loc[
            master_df['departamento'].notna() & master_df['municipio'].isna(),
            'municipio'
        ] = master_df.loc[
            master_df['departamento'].notna() & master_df['municipio'].isna(),
            'departamento'
        ].astype(str) + " (Sin especificar)"

        # Step 4: Merge crime counts
        for crime_type, agg_df in aggregated_dfs.items():
            # Keep only the count column and merge keys
            count_col = [col for col in agg_df.columns if col.startswith('count_')][0]
            merge_cols = ['location_id', 'date', count_col]

            master_df = master_df.merge(
                agg_df[merge_cols],
                on=['location_id', 'date'],
                how='left'
            )

        # Fill NaNs with 0 for count columns only
        count_columns = [col for col in master_df.columns if col.startswith('count_')]
        for col in count_columns:
            master_df[col] = master_df[col].fillna(0)

        # Sort by date and location_id
        master_df = master_df.sort_values(['date', 'location_id']).reset_index(drop=True)

        print(f"Master DataFrame created: {len(master_df)} rows, {len(master_df.columns)} columns")
        print(f"Columns: {list(master_df.columns)}")
        print(f"Date range: {master_df['date'].min()} to {master_df['date'].max()}")
        print(f"Unique locations: {master_df['location_id'].nunique()}")
        print(f"Locations with metadata: {master_df['departamento'].notna().sum()}")

        self.master_df = master_df
        return master_df
    
    def run(self) -> pd.DataFrame:
        """
        Run the complete ETL pipeline.
        
        Returns:
            Master DataFrame ready for feature engineering
        """
        print("=" * 60)
        print("Starting Crime Data Integration Pipeline")
        print("=" * 60)
        
        # Step 1: Load all datasets
        self.load_all_datasets()
        
        # Step 2: Filter high-impact captures
        self.filter_high_impact_captures()
        
        # Step 3: Aggregate and merge
        master_df = self.merge_datasets()
        
        print("\n" + "=" * 60)
        print("ETL Pipeline Completed Successfully")
        print("=" * 60)
        
        return master_df


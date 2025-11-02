#!/usr/bin/env python3
"""
Parse IBIF v2.0 Excel file and extract biodiversity impact factors.

This script reads the IBIF_v2.xlsx file, extracts all available impact factor columns,
and creates cleaned CSV files for each pressure × direct driver combination.

IBIF (Intactness-based Biodiversity Impact Factors) provides country-level impact factors
for quantifying biodiversity footprints using the MSA (Mean Species Abundance) metric.

Reference: Schipper et al. (2025), Scientific Data 12:1660
"""

import pandas as pd
from pathlib import Path
import json

# Paths
PROJECT_ROOT = Path(__file__).parent
IBIF_FILE = PROJECT_ROOT / "sources" / "IBIF_v2.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "sources" / "msa"


def load_ibif():
    """
    Load IBIF Excel file and return both dataframes.

    Returns:
        tuple: (df_pressure, df_direct_driver) - Two dataframes from both sheets
    """
    print(f"Loading IBIF data from: {IBIF_FILE}")

    xl = pd.ExcelFile(IBIF_FILE)
    print(f"Available sheets: {xl.sheet_names}")

    # Load both relevant sheets
    print(f"\nLoading sheet: 'BIFs per pressure'")
    df_pressure = pd.read_excel(IBIF_FILE, sheet_name="BIFs per pressure")

    print(f"Loading sheet: 'BIFs per direct driver'")
    df_direct_driver = pd.read_excel(IBIF_FILE, sheet_name="BIFs per direct driver")

    return df_pressure, df_direct_driver


def explore_columns(df):
    """
    Print information about all columns in the IBIF dataframe.

    Args:
        df (pd.DataFrame): IBIF dataframe
    """
    print("\n" + "=" * 80)
    print("IBIF COLUMN EXPLORATION")
    print("=" * 80)

    print(f"\nDataframe shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\nFirst few rows:")
    print(df.head())

    print(f"\n\nColumn names ({len(df.columns)} total):")
    print("-" * 80)
    for i, col in enumerate(df.columns, 1):
        dtype = str(df[col].dtype)
        non_null = df[col].notna().sum()
        print(f"{i:3d}. {col:50s} | dtype: {dtype:10s} | non-null: {non_null:4d}")

    # Try to identify country code column
    possible_country_cols = ["Country_Code", "Country", "country_code", "ISO3", "ISO"]
    country_col = None
    for col in possible_country_cols:
        if col in df.columns:
            country_col = col
            break

    if country_col:
        print(f"\n\nIdentified country code column: '{country_col}'")
        print(f"Number of countries: {df[country_col].nunique()}")
        print(f"Sample countries: {df[country_col].head(10).tolist()}")
    else:
        print(f"\n\nWarning: Could not identify country code column!")
        print(f"First column '{df.columns[0]}' will be used as index")

    return country_col


def categorize_columns(df_pressure, df_direct, country_col):
    """
    Categorize IBIF columns by pressure and direct driver.

    Args:
        df_pressure (pd.DataFrame): IBIF 'per pressure' dataframe
        df_direct (pd.DataFrame): IBIF 'per direct driver' dataframe
        country_col (str): Name of country code column

    Returns:
        dict: Mapping of categories to column names and sheet source
    """
    print("\n" + "=" * 80)
    print("COLUMN CATEGORIZATION")
    print("=" * 80)

    # Column naming patterns from 'BIFs per direct driver' sheet:
    # HL = Habitat Loss, HF = Habitat Fragmentation, HD = Habitat Disturbance
    # _Cr = Cropland, _Pa = Pasture, _Pl = Plantation, _Ur = Urban, _Mi = Mines
    # _LU = Land Use (aggregate), _R = Roads

    categories = {
        # From 'BIFs per pressure' sheet
        "climate_co2": ("CO2_overall", "pressure"),
        "nitrogen_nox": ("NOx_overall", "pressure"),
        "nitrogen_nh3": ("NH3_overall", "pressure"),

        # From 'BIFs per direct driver' sheet - Habitat Loss
        "land_cropland_loss": ("HL_Cr_overall", "direct"),
        "land_pasture_loss": ("HL_Pa_overall", "direct"),
        "land_urban_loss": ("HL_Ur_overall", "direct"),
        "land_forestplantations_loss": ("HL_Pl_overall", "direct"),

        # Habitat Fragmentation - aggregate for all land use
        "land_fragmentation_aggregate": ("HF_LU_overall", "direct"),

        # Excluded (conservative mapping)
        "land_mines_loss": ("HL_Mi_overall", "direct"),
        "land_disturb_aggregate": ("HD_LU_overall", "direct"),
        "roads_frag": ("HF_R_overall", "direct"),
        "roads_disturb": ("HD_R_overall", "direct"),
    }

    # Verify columns exist
    print("\nVerifying columns:")
    for category, (col_name, sheet) in categories.items():
        df = df_pressure if sheet == "pressure" else df_direct
        exists = col_name in df.columns
        status = "✓" if exists else "✗"
        print(f"{status} {category:35s} | {col_name:20s} | sheet: {sheet}")

    return categories


def export_csv_files(df_pressure, df_direct, country_col, categories):
    """
    Export cleaned CSV files for each IBIF category.

    Args:
        df_pressure (pd.DataFrame): IBIF 'per pressure' dataframe
        df_direct (pd.DataFrame): IBIF 'per direct driver' dataframe
        country_col (str): Name of country code column
        categories (dict): Categorized columns with (col_name, sheet) tuples
    """
    print("\n" + "=" * 80)
    print("EXPORTING CSV FILES")
    print("=" * 80)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Set country code as index
    df_pressure_indexed = df_pressure.set_index(country_col)
    df_direct_indexed = df_direct.set_index(country_col)

    # Export mappings: (category_key, output_filename, include_in_calculation)
    exports = [
        ("climate_co2", "ibif_co2.csv", True),
        ("nitrogen_nox", "ibif_nox.csv", True),
        ("nitrogen_nh3", "ibif_nh3.csv", True),
        ("land_cropland_loss", "ibif_cropland_loss.csv", True),
        ("land_pasture_loss", "ibif_pasture_loss.csv", True),
        ("land_urban_loss", "ibif_urban_loss.csv", True),
        ("land_forestplantations_loss", "ibif_forestplantations_loss.csv", True),
        ("land_fragmentation_aggregate", "ibif_land_fragmentation.csv", True),
    ]

    exported_files = []

    for category_key, filename, include in exports:
        if category_key not in categories:
            print(f"⚠️  Warning: Category {category_key} not found")
            continue

        col_name, sheet = categories[category_key]

        # Select the appropriate dataframe
        df_indexed = df_pressure_indexed if sheet == "pressure" else df_direct_indexed

        if col_name not in df_indexed.columns:
            print(f"⚠️  Warning: Column {col_name} not found in {sheet} sheet")
            continue

        # Export single-column CSV
        output_path = OUTPUT_DIR / filename
        df_export = df_indexed[[col_name]].copy()
        df_export.columns = ["impact_factor"]  # Standardize column name
        df_export.to_csv(output_path)

        status = "✓" if include else "⊗"
        print(f"{status} Exported {filename:40s} | {len(df_export):4d} countries | column: {col_name}")
        exported_files.append(filename)

    print(f"\n✓ Successfully exported {len(exported_files)} CSV files to: {OUTPUT_DIR}")

    return exported_files


def create_metadata_file(df_pressure, df_direct, categories, country_col, exported_files):
    """
    Create a JSON metadata file with comprehensive information about the IBIF file structure.

    Args:
        df_pressure (pd.DataFrame): IBIF 'per pressure' dataframe
        df_direct (pd.DataFrame): IBIF 'per direct driver' dataframe
        categories (dict): Categorized columns with (col_name, sheet) tuples
        country_col (str): Name of country code column
        exported_files (list): List of exported CSV filenames
    """
    countries = sorted(df_direct[country_col].unique().tolist())
    metadata = {
        "source_file": str(IBIF_FILE.name),
        "parsing_info": {
            "country_column": country_col,
            "total_countries": len(countries),
            "countries": countries
        },
        "sheets": {},
        "column_to_file_mapping": {},
        "file_to_column_mapping": {}
    }

    # Process both sheets
    sheets_data = {
        "BIFs per pressure": df_pressure,
        "BIFs per direct driver": df_direct
    }

    for sheet_name, df in sheets_data.items():
        sheet_info = {
            "row_count": int(df.shape[0]),
            "column_count": int(df.shape[1]),
            "columns": []
        }

        # Collect column information
        for col in df.columns:
            col_info = {
                "name": col,
                "dtype": str(df[col].dtype),
                "non_null_count": int(df[col].notna().sum()),
                "null_count": int(df[col].isna().sum()),
                "is_country_column": col == country_col
            }

            # Add sample values for non-numeric columns
            if df[col].dtype == 'object':
                col_info["sample_values"] = df[col].dropna().head(5).tolist()

            sheet_info["columns"].append(col_info)

        metadata["sheets"][sheet_name] = sheet_info

    # Create column to file mapping
    for category_key, (col_name, sheet_type) in categories.items():
        sheet_name = "BIFs per pressure" if sheet_type == "pressure" else "BIFs per direct driver"

        # Find the output file for this category
        output_file = None
        exports_mapping = [
            ("climate_co2", "ibif_co2.csv"),
            ("nitrogen_nox", "ibif_nox.csv"),
            ("nitrogen_nh3", "ibif_nh3.csv"),
            ("land_cropland_loss", "ibif_cropland_loss.csv"),
            ("land_pasture_loss", "ibif_pasture_loss.csv"),
            ("land_urban_loss", "ibif_urban_loss.csv"),
            ("land_forestplantations_loss", "ibif_forestplantations_loss.csv"),
            ("land_fragmentation_aggregate", "ibif_land_fragmentation.csv"),
        ]

        for cat, filename in exports_mapping:
            if cat == category_key:
                output_file = filename
                break

        mapping_entry = {
            "sheet": sheet_name,
            "category": category_key,
            "output_file": output_file,
            "exported": output_file in exported_files if output_file else False
        }

        metadata["column_to_file_mapping"][col_name] = mapping_entry

        # Build reverse mapping
        if output_file:
            metadata["file_to_column_mapping"][output_file] = {
                "source_column": col_name,
                "source_sheet": sheet_name,
                "category": category_key
            }

    # Write metadata to JSON file
    metadata_path = OUTPUT_DIR / "ibif_metadata.json"
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n✓ Created metadata file: {metadata_path}")

    return metadata_path


def create_column_mapping_doc(categories, country_col):
    """
    Create a documentation file mapping IBIF columns to output files.

    Args:
        categories (dict): Categorized columns with (col_name, sheet) tuples
        country_col (str): Name of country code column
    """
    doc_path = PROJECT_ROOT / "ibif_column_mapping.md"

    with open(doc_path, "w") as f:
        f.write("# IBIF Column Mapping\n\n")
        f.write("Mapping from IBIF v2.0 Excel columns to cleaned CSV output files.\n\n")
        f.write(f"**Country Code Column:** `{country_col}`\n\n")
        f.write("**Source Sheets:**\n")
        f.write("- `BIFs per pressure`: Aggregate impact factors per environmental pressure\n")
        f.write("- `BIFs per direct driver`: Impact factors split by GLOBIO direct drivers (HL, HF, HD)\n\n")

        f.write("## Column Naming Convention\n\n")
        f.write("From 'BIFs per direct driver' sheet:\n")
        f.write("- **HL** = Habitat Loss\n")
        f.write("- **HF** = Habitat Fragmentation\n")
        f.write("- **HD** = Habitat Disturbance\n")
        f.write("- **_Cr** = Cropland\n")
        f.write("- **_Pa** = Pasture\n")
        f.write("- **_Pl** = Plantation forest\n")
        f.write("- **_Ur** = Urban\n")
        f.write("- **_Mi** = Mines\n")
        f.write("- **_LU** = Land Use (aggregate across all types)\n")
        f.write("- **_R** = Roads\n")
        f.write("- **_overall** = Combined species group (arithmetic mean of plants + birds & mammals)\n\n")

        f.write("## Columns Used for MSA/€ Calculation\n\n")
        f.write("| Category | IBIF Column | Sheet | Output File | IPBES Driver |\n")
        f.write("|----------|-------------|-------|-------------|---------------|\n")

        mappings = [
            ("climate_co2", "ibif_co2.csv", "Climate Change"),
            ("nitrogen_nox", "ibif_nox.csv", "Pollution → Nitrogen deposition"),
            ("nitrogen_nh3", "ibif_nh3.csv", "Pollution → Nitrogen deposition"),
            ("land_cropland_loss", "ibif_cropland_loss.csv", "Land Use → Cropland → Habitat loss"),
            ("land_pasture_loss", "ibif_pasture_loss.csv", "Land Use → Pasture → Habitat loss"),
            ("land_urban_loss", "ibif_urban_loss.csv", "Land Use → Urban → Habitat loss"),
            ("land_forestplantations_loss", "ibif_forestplantations_loss.csv", "Land Use → Forest plantations → Habitat loss"),
            ("land_fragmentation_aggregate", "ibif_land_fragmentation.csv", "Land Use → All types → Fragmentation (aggregate)"),
        ]

        for category_key, output_file, ipbes_driver in mappings:
            if category_key in categories:
                col_name, sheet = categories[category_key]
                f.write(f"| {category_key} | `{col_name}` | {sheet} | {output_file} | {ipbes_driver} |\n")
            else:
                f.write(f"| {category_key} | ⚠️ NOT FOUND | - | {output_file} | {ipbes_driver} |\n")

        f.write("\n## Important Note on Fragmentation\n\n")
        f.write("**Habitat Fragmentation** in IBIF is calculated as an aggregate impact across all land use types ")
        f.write("(cropland, pasture, urban), not per land type. This is because fragmentation depends on the ")
        f.write("spatial pattern of ALL land use combined, which determines patch sizes of remaining natural habitat.\n\n")
        f.write("The `HF_LU_overall` factor represents the total fragmentation impact per unit of land use area. ")
        f.write("During calculation, this should be applied proportionally to each land type based on their areas.\n\n")

        f.write("## Columns Excluded (Conservative Mapping)\n\n")
        f.write("| Category | IBIF Column | Reason |\n")
        f.write("|----------|-------------|--------|\n")

        excluded = [
            ("land_mines_loss", "HL_Mi_overall", "No clear EXIOBASE mapping for mining areas"),
            ("land_disturb_aggregate", "HD_LU_overall", "Disturbance by mines - no EXIOBASE mapping"),
            ("roads_frag", "HF_R_overall", "Requires road length data not in EXIOBASE"),
            ("roads_disturb", "HD_R_overall", "Requires road length data not in EXIOBASE"),
        ]

        for category_key, col_name, reason in excluded:
            if category_key in categories:
                f.write(f"| {category_key} | `{col_name}` | {reason} |\n")

    print(f"\n✓ Created column mapping documentation: {doc_path}")


def main():
    """Main execution function."""
    print("\n" + "=" * 80)
    print("IBIF v2.0 PARSER")
    print("=" * 80)
    print("\nThis script reads IBIF_v2.xlsx and extracts impact factor columns")
    print("for calculating MSA/€ biodiversity impact factors.\n")

    # Load data from both sheets
    df_pressure, df_direct = load_ibif()

    # Explore columns (just show the direct driver sheet for detail)
    print("\n" + "=" * 80)
    print("EXPLORING 'BIFs per direct driver' SHEET")
    print("=" * 80)
    country_col = explore_columns(df_direct)

    # Categorize columns
    categories = categorize_columns(df_pressure, df_direct, country_col)

    # Export CSV files
    exported_files = export_csv_files(df_pressure, df_direct, country_col, categories)

    # Create metadata file (JSON)
    metadata_path = create_metadata_file(df_pressure, df_direct, categories, country_col, exported_files)

    # Create documentation (Markdown)
    create_column_mapping_doc(categories, country_col)

    print("\n" + "=" * 80)
    print("✓ PARSING COMPLETE")
    print("=" * 80)
    print(f"\nGenerated files:")
    print(f"1. Metadata (JSON): {metadata_path}")
    print(f"2. Column mapping (Markdown): ibif_column_mapping.md")
    print(f"3. CSV files ({len(exported_files)}): {OUTPUT_DIR}")
    print(f"\nNext steps:")
    print(f"1. Review the metadata file for complete structure information")
    print(f"2. Check extracted CSV files: {OUTPUT_DIR}")
    print(f"3. Note: Fragmentation is aggregate across all land types (HF_LU_overall)")
    print(f"4. Proceed with EXIOBASE grouping patterns in arguments.json")
    print()


if __name__ == "__main__":
    main()

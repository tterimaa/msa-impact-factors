# MSA/€ Biodiversity Impact Factors

Calculate MSA/€ (Mean Species Abundance loss per Euro) biodiversity impact factors by combining EXIOBASE input-output data with IBIF (Intactness-based Biodiversity Impact Factors).

---

## Overview

This project adapts the PDF/€ calculation pipeline (from `/Users/tterimaa/code/pdf-calculation`) to use **IBIF v2.0** instead of LC-IMPACT, generating MSA-based biodiversity footprints.

## Data Sources

### IBIF v2.0

**Zenodo Repository:** https://zenodo.org/records/16234138

**Download:** The Excel file `IBIF_v2.xlsx` should be downloaded from the Zenodo repository above and placed in the `sources/` directory.

**Dataset Metadata:**
- **Title:** IBIF: Intactness-based biodiversity impact factors
- **Version:** v2
- **DOI:** 10.5281/zenodo.16234138
- **License:** Creative Commons Attribution 4.0 International
- **Published:** July 21, 2025
- **File:** IBIF_v2.xlsx (75.0 kB)

**Authors:**
- Alexandra Marques (Netherlands Environmental Assessment Agency)
- Martijn van der Marel (Netherlands Environmental Assessment Agency & PBL)
- Aafke M. Schipper (PBL)

**Reference:** Schipper, A.M., van der Marel, M., Bakkenes, M. et al. (2025). Impact factors for quantifying country-level terrestrial biodiversity intactness footprints (IBIF). *Scientific Data* 12:1660. https://doi.org/10.1038/s41597-025-05946-1

**Description:**
Country-level biodiversity impact factors (BIFs) for attributing losses in local terrestrial biodiversity intactness to environmental pressures. The dataset covers five pressure categories: CO₂ emissions, NH₃ emissions, NOx emissions, five land use categories, and roads—spanning 234 countries. Factors are derived from the GLOBIO model using the mean species abundance (MSA) indicator.

**Coverage:**
- 234 countries
- 3 species groups (plants, birds & mammals, combined)
- 5 environmental pressures
- Units: MSA-loss·km²·yr/kg or MSA-loss·km²/km²

### EXIOBASE 3.8.2
**Source:** https://www.exiobase.eu/

**Used Versions:**
- **2011 pxp**: Consumption structure (Leontief inverse)
- **2019 pxp**: Monetary impact factors (most recent € values)

**Location:** `/Users/tterimaa/code/pdf-calculation/sources/`
- `IOT_2011_pxp.zip`
- `IOT_2019_pxp.zip`

## Calculation Pipeline

### Implementation Status

- ✅ **NOx nitrogen deposition** - Complete in `notebooks/nox.ipynb` → `csv/msa-nox.csv`
- 🔨 **NH3 nitrogen deposition** - Steps 1-4 complete in `notebooks/nox.ipynb` (needs Step 5: IBIF application + save)
- ⏳ **CO2 climate change** - Planned
- ⏳ **Land use** - Planned
- ⏳ **Automated pipeline** - Planned

### 5-Step Process

The calculation uses multi-regional input-output analysis (MRIO) to trace consumption-based biodiversity footprints. See `notebooks/nox.ipynb` for the complete implementation.

**1. DRorigin** - Consumption-Based Accounting
```
DRorigin = diag(F) × L × Y
```
Calculate environmental stressor in each impact region driven by consumption.
- Uses **EXIOBASE 2011** for L matrix (stable consumption structure)

**2. DRshare** - Normalize to Shares
```
DRshare = DRorigin / Σ(DRorigin)
```
Each consumption column sums to 1.0.

**3. DRunit** - Expand ROW Regions
Expand 5 ROW regions (WE, WA, WF, WL, WM) to 234 individual countries.
- Allocates regional shares evenly to all countries in each ROW region

**4. DRfactor** - Calculate Monetary Factors
```
DRfactor = DRunit × (F_2019 / x_2019)
```
Apply emission intensities to get stressor/€.
- Uses **EXIOBASE 2019** for most recent monetary values

**5. MSA/€** - Apply IBIF Factors
```
MSA/€ = Σ(DRfactor × IBIF)
```
Multiply by IBIF characterization factors and sum over impact regions.

### Detailed Documentation

See [`EXIOBASE_IBIF_MAPPING.md`](EXIOBASE_IBIF_MAPPING.md) for:
- Complete mathematical formulas and implementation details
- Step-by-step calculation methodology with code examples
- EXIOBASE stressor to IBIF factor mappings
- Country harmonization and ROW allocation

---

## Outputs

### File Structure

```
sources/msa/                          # Parsed IBIF factors
├── ibif_co2.csv                      # (234 countries each)
├── ibif_nox.csv
├── ibif_nh3.csv
├── ibif_cropland_loss.csv
├── ibif_pasture_loss.csv
├── ibif_urban_loss.csv
├── ibif_forestplantations_loss.csv
└── ibif_land_fragmentation.csv

notebooks/csv/                        # ✅ Calculated MSA/€ results (current)
└── msa-nox.csv                       # (8,800 rows) ✅ Complete
    # msa-nh3.csv - needs Step 5 implementation (IBIF factors + save)

pipeline/output/msa/                  # ⏳ Future automated pipeline outputs
├── msa-co2.csv
├── msa-nox.csv
├── msa-nh3.csv
├── msa-cropland-loss.csv
├── msa-pasture-loss.csv
├── msa-urban-loss.csv
├── msa-forestplantations-loss.csv
└── msa-land-fragmentation.csv
```

### Output Format

**CSV Structure:**
```csv
region,sector,msa_per_euro
FI,Wheat,6.681e-09
FI,Dairy products,8.234e-09
...
```

**Dimensions:** 8,800 rows (44 EXIOBASE regions × 200 sectors)
- Note: ROW regions (WA, WE, WF, WL, WM) are excluded from consumption columns
- Impact allocation covers all 234 IBIF countries

**Units:** MSA-loss·km²·yr per €

---

## Country Code Conversion

**Critical Implementation Detail:**

EXIOBASE uses **ISO alpha-2** codes (2 letters: `FI`, `SE`, `DE`), while IBIF uses **ISO alpha-3** codes (3 letters: `FIN`, `SWE`, `DEU`).

**Solution:** Convert IBIF to alpha-2 at load time using `pycountry`:

---

## EXIOBASE → IBIF Mapping

### Climate Change
- **EXIOBASE:** 6 CO2 emission types
- **Grouping:** `CO2.*` → "CO2 - Total"
- **IBIF:** `CO2_overall` (global factor: 3.9e-07)
- **Output:** `msa-co2.csv`

### Pollution (Nitrogen Deposition)
- **EXIOBASE:** 24 NOx types, 4 NH3 types
- **Grouping:** `NOx.*`, `NH3.*`
- **IBIF:** `NOx_overall`, `NH3_overall` (country-specific)
- **Outputs:** `msa-nox.csv`, `msa-nh3.csv`

### Land Use
- **EXIOBASE:** 13 cropland + 3 pasture + 1 urban + 2 forestry = 19 types
- **Grouping:** Aggregate to 4 land types
- **IBIF:** `HL_Cr_overall`, `HL_Pa_overall`, `HL_Ur_overall`, `HL_Pl_overall`
- **Outputs:** 4 habitat loss files + 1 aggregate fragmentation file

**Special Case:** Fragmentation is aggregate across all land types (not per land type).

### Complete Mapping

See [`docs/exiobase_ibif_mapping.md`](docs/exiobase_ibif_mapping.md) for detailed patterns.

## Key Findings & Decisions

### 1. Fragmentation is Aggregate

**Discovery:** IBIF provides `HF_LU_overall` as a **single aggregate factor** for all land types combined, not separate factors per land type.

**Why?** Fragmentation depends on the spatial pattern of ALL land use together (determines patch sizes of natural habitat).

### 2. Nitrogen Deposition ≠ Acidification

**Important:** NOx and NH3 in IBIF cause **nitrogen deposition** (plants only), NOT acidification/ozone as in LC-IMPACT.

**Impact Pathway:**
- **LC-IMPACT:** NOx → Acidification + Ozone | NH3 → Acidification
- **IBIF:** NOx → Nitrogen deposition | NH3 → Nitrogen deposition

### 3. Conservative Mapping

**Excluded Pressures:**
- CH4, N2O (IBIF has CO2 only)
- SOx, NMVOC (not in IBIF)
- Phosphorus, Nitrogen to water (not in IBIF)
- Water consumption (not in IBIF)

---

## Testing & Validation

### Unit Tests

```bash
# Test IBIF parser
python3 parse_ibif.py

# Check outputs
ls -lh sources/msa/ibif_*.csv

# Verify 234 countries in each file
wc -l sources/msa/ibif_co2.csv  # Should be 235 (234 + header)
```

### Calculation Tests

```bash
# Test mode (CO2 only, faster)
python3 pipeline/calculate_msa.py --test

# Single pressure
python3 pipeline/calculate_msa.py --pressure co2

# Full calculation (all 8 pressures)
python3 pipeline/calculate_msa.py
```

### Validation Checks

1. **Share normalization:** All `DRshare` columns sum to 1.0
2. **Non-negative values:** All MSA/€ ≥ 0
3. **High-impact sectors:** Agriculture, energy, transport show high impacts

## References

### Papers

1. **IBIF Dataset:**
   Schipper, A.M., van der Marel, M., Bakkenes, M. et al. (2025). Impact factors for quantifying country-level terrestrial biodiversity intactness footprints (IBIF). *Scientific Data* 12:1660. https://doi.org/10.1038/s41597-025-05946-1

2. **GLOBIO Model:**
   Schipper, A.M., et al. (2020). Projecting terrestrial biodiversity intactness with GLOBIO 4. *Global Change Biology* 26:760-771.

3. **EXIOBASE:**
   Stadler, K., et al. (2018). EXIOBASE 3: Developing a time series of detailed environmentally extended multi-regional input-output tables. *Journal of Industrial Ecology* 22(3):502-515.

4. **LC-IMPACT (for comparison):**
   Verones, F., et al. (2020). LC-IMPACT: A regionalized life cycle damage assessment method. *Journal of Industrial Ecology* 24:1201-1219.

### Resources

- **IBIF Website:** https://www.globio.info/
- **EXIOBASE:** https://www.exiobase.eu/
- **IPBES:** https://www.ipbes.net/

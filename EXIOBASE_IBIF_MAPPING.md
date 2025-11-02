# EXIOBASE to IBIF Mapping Documentation

## Status

**Implementation Status:**
- ✅ **NOx nitrogen deposition** - Complete in `notebooks/nox.ipynb` → `csv/msa-nox.csv`
  - All 5 steps implemented and saved
- 🔨 **NH3 nitrogen deposition** - Partially complete in `notebooks/nox.ipynb`
  - Steps 1-4 complete (up to `dr_f_nh3` monetary factors)
  - Missing: Step 5 (apply IBIF factors and sum) + save to CSV
- ⏳ **CO2 climate change** - Planned
- ⏳ **Land use (5 types)** - Planned
- ⏳ **Roads** - Planned

**Last Updated:** 2025-11-02

---

## 1. Introduction

This document describes how EXIOBASE environmental stressors are mapped to IBIF (Intactness-based Biodiversity Impact Factors) for calculating MSA/€ impact factors.

### Purpose

Calculate biodiversity impacts of economic activities by combining:
- **EXIOBASE**: Environmentally-extended multi-regional input-output database (economic data + environmental stressors)
- **IBIF**: Country-specific biodiversity impact factors based on Mean Species Abundance (MSA) metric

### Metric

**MSA (Mean Species Abundance)**: Measures terrestrial biodiversity intactness
- Scale: 0 to 1
- 1 = Fully intact species assemblage (pristine conditions)
- 0 = All original species extirpated
- MSA-loss = 1 - MSA

### Scope

- **Geographic**: Country-level impacts (234 countries covered by IBIF)
- **Ecosystems**: Terrestrial biodiversity only (not aquatic)
- **Species groups**: Vascular plants and warm-blooded vertebrates (birds & mammals)
- **Applications**: Consumption-based and production-based biodiversity footprints

---

## 2. IBIF Environmental Pressures

IBIF covers exactly 5 environmental pressures that affect terrestrial biodiversity:

| Pressure | Direct Drivers | Species Affected | Units | IBIF Dataset |
|----------|----------------|------------------|-------|--------------|
| CO2 emissions | Climate change | Plants, vertebrates | MSA-loss·km²·yr·kg⁻¹ CO2 | ibif_co2.csv |
| NH3 emissions | Nitrogen deposition | Plants only | MSA-loss·km²·yr·kg⁻¹ NH3 | ibif_nh3.csv |
| NOx emissions | Nitrogen deposition | Plants only | MSA-loss·km²·yr·kg⁻¹ NOx | ibif_nox.csv |
| Land use | Habitat loss, fragmentation, disturbance | Plants, vertebrates | MSA-loss·km²·km⁻² | ibif_cropland_loss.csv, etc. |
| Roads | Habitat fragmentation, disturbance | Vertebrates only | MSA-loss·km²·km⁻¹ | (calculated via fuel use proxy) |

### What IBIF Does NOT Cover

**Air pollution not included:**
- SOx (sulfur oxides)
- Particulate matter (PM2.5, PM10)
- Pesticides
- Heavy metals to air
- Other air pollutants

**Water pollution not included:**
- Nitrogen to water (aquatic eutrophication)
- Phosphorus to water/soil
- Other water pollutants

**Resource use not included:**
- Water consumption
- Other resource extraction

**Direct exploitation excluded:**
- Hunting (explicitly excluded in IBIF methodology due to difficulty attributing to economic activities)
- Fishing
- Other direct wildlife exploitation

---

## 3. Nitrogen Pollution Mapping

### 3.1 NH3 (Ammonia) Mapping

All atmospheric ammonia emissions from EXIOBASE are mapped to `NH3_overall` IBIF factor.

**EXIOBASE stressors mapped to IBIF:**

| EXIOBASE Stressor Name | Mapped to IBIF Factor |
|------------------------|----------------------|
| NH3 - combustion - air | NH3_overall |
| NH3 - agriculture - air | NH3_overall |
| NH3 - waste - air | NH3_overall |
| NH3 - non combustion - N- fertilizer production - air | NH3_overall |

**Total**: 4 NH3 stressors

**Rationale**: All atmospheric ammonia emissions contribute to nitrogen deposition on terrestrial ecosystems, affecting plant communities through eutrophication and acidification.

**Units**: MSA-loss·km²·yr·kg⁻¹ NH3

**Data source**: `sources/msa/ibif_nh3.csv`

### 3.2 NOx (Nitrogen Oxides) Mapping

All atmospheric nitrogen oxide emissions from EXIOBASE are mapped to `NOx_overall` IBIF factor.

**EXIOBASE stressors mapped to IBIF:**

| EXIOBASE Stressor Name | Mapped to IBIF Factor |
|------------------------|----------------------|
| NOx - combustion - air | NOx_overall |
| NOx - non combustion - Agglomeration plant - pellets - air | NOx_overall |
| NOx - non combustion - Agglomeration plant - sinter - air | NOx_overall |
| NOx - non combustion - Bricks production - air | NOx_overall |
| NOx - non combustion - Cement production - air | NOx_overall |
| NOx - non combustion - Chemical wood pulp, dissolving grades - air | NOx_overall |
| NOx - non combustion - Chemical wood pulp, soda and sulphate, other than dissolving grades - air | NOx_overall |
| NOx - non combustion - Chemical wood pulp, sulphite, other than dissolving grades - air | NOx_overall |
| NOx - non combustion - Glass production - air | NOx_overall |
| NOx - non combustion - Lime production - air | NOx_overall |
| NOx - non combustion - Nickel, unwrought - air | NOx_overall |
| NOx - non combustion - Oil refinery - air | NOx_overall |
| NOx - non combustion - Pig iron production, blast furnace - air | NOx_overall |
| NOx - non combustion - Production of coke oven coke - air | NOx_overall |
| NOx - non combustion - Production of gascoke - air | NOx_overall |
| NOx - non combustion - Refined copper; unwrought, not alloyed - air | NOx_overall |
| NOx - non combustion - Refined lead, unwrought - air | NOx_overall |
| NOx - non combustion - Semi-chemical wood pulp, pulp of fibers other than wood - air | NOx_overall |
| NOx - non combustion - Steel production: basic oxygen furnace - air | NOx_overall |
| NOx - non combustion - Steel production: electric arc furnace - air | NOx_overall |
| NOx - non combustion - Sulphuric acid production - air | NOx_overall |
| NOx - non combustion - Unrefined copper; copper anodes for electrolytic refining - air | NOx_overall |
| NOx - non combustion - Zinc, unwrought, not alloyed - air | NOx_overall |

**Total**: 26 NOx stressors (1 combustion + 25 industrial processes)

**Rationale**: All atmospheric nitrogen oxide emissions contribute to nitrogen deposition on terrestrial ecosystems, regardless of source (combustion or industrial processes). NOx undergoes atmospheric transformation and deposition similar to NH3.

**Units**: MSA-loss·km²·yr·kg⁻¹ NOx

**Data source**: `sources/msa/ibif_nox.csv`

### 3.3 Species Coverage for Nitrogen

**Important**: Nitrogen deposition only affects **plants**, not vertebrates, according to the GLOBIO model.

IBIF provides three versions of impact factors:
- `_plants`: Impact on vascular plants only
- `_vert`: Impact on vertebrates only (= 0 for nitrogen)
- `_overall`: Arithmetic mean of plants + vertebrates

**For nitrogen deposition:**
```
NH3_overall = (NH3_plants + 0) / 2 = NH3_plants / 2
NOx_overall = (NOx_plants + 0) / 2 = NOx_plants / 2
```

The `_overall` factor is half the plant-only impact.

### 3.4 Excluded Nitrogen Stressors

The following nitrogen-related EXIOBASE stressors are **NOT mapped** to IBIF:

| EXIOBASE Stressor | Reason for Exclusion |
|-------------------|---------------------|
| N2O - combustion - air | Greenhouse gas (climate forcing), not nitrogen deposition |
| N2O - agriculture - air | Greenhouse gas (climate forcing), not nitrogen deposition |
| N - agriculture - water | Aquatic eutrophication; IBIF covers terrestrial ecosystems only |
| N - waste - water | Aquatic eutrophication; IBIF covers terrestrial ecosystems only |

**Note**: N2O could potentially be included in future climate change mappings using GWP conversion factors, but is excluded from nitrogen deposition impacts.

---

## 4. Country Harmonization and ROW Allocation

### The Challenge

- **EXIOBASE**: ~50 regions (mix of individual countries and aggregated regions like "WA" for Rest of Asia-Pacific)
- **IBIF**: 234 country-specific impact factors
- **Gap**: Many countries exist in IBIF but not as separate entities in EXIOBASE

### ROW (Rest of World) Region Allocation

Countries not separately represented in EXIOBASE are grouped into 5 ROW regions:

| ROW Region | Countries (in arguments.json) | Example |
|------------|-----------|---------|
| row_eu | 22 European countries | Andorra, Albania, Belarus, Serbia, Ukraine |
| row_asia_pacific | 54 Asian/Pacific countries | Marshall Islands, Mongolia, Nepal, Fiji |
| row_africa | 58 African countries | Chad, Malawi, Zimbabwe |
| row_america | 54 American countries | Bolivia, Paraguay, Uruguay |
| row_middle_east | 16 Middle Eastern countries | Jordan, Lebanon, Yemen |

**Total**: 204 countries in ROW region mappings
**Note**: Actual ROW allocation uses only countries present in both arguments.json AND IBIF dataset (~189 countries)

### Allocation Methodology

**For countries in IBIF but NOT in EXIOBASE:**

1. Country is assigned to one ROW region (e.g., Marshall Islands → row_asia_pacific)
2. EXIOBASE contains aggregated emissions for that region (e.g., "WA" = Rest of Asia-Pacific)
3. Regional emissions are divided evenly among all countries in that ROW region:

```
Allocated_Emissions_per_country = Regional_Emissions_total / Number_of_countries_in_ROW_region
```

4. Each country then multiplies its allocated emissions by its own IBIF factor:

```
Impact = Allocated_Emissions × IBIF_Factor_for_that_specific_country
```

**Example calculation:**
- Marshall Islands is in row_asia_pacific (54 countries)
- EXIOBASE region "WA" has 1,000 kg total NH3 emissions
- Marshall Islands allocated emissions: 1,000 / 54 = 18.5 kg NH3
- Marshall Islands impact: 18.5 kg × IBIF_NH3_MHL factor = MSA-loss·km²·yr

**For countries in EXIOBASE but NOT in IBIF:**

- Log a warning during calculation
- Handling strategy TBD (options: skip, use nearest neighbor, use regional average)
- **Important**: IBIF has NO regional average factors - only 234 country-specific factors

### Key Points

1. **ROW mapping allocates EMISSIONS**, not impact factors
2. Each country always uses its own IBIF factor (no averaging of factors)
3. The even division of emissions is a simplification - assumes equal per-capita activity
4. IBIF dataset contains only country-specific factors, no regional aggregates

---

## 5. IBIF Impact Factor Structure

### Country-Specific Factors

- **234 countries** covered by IBIF
- Each country has unique impact factors
- Based on GLOBIO 4 biodiversity model + TM5-FASST atmospheric transport model

### Why Factors Vary by Country

**Atmospheric transport patterns:**
- NH3 and NOx emissions undergo atmospheric transport before deposition
- TM5-FASST source-receptor matrices model transboundary pollution flows
- Some countries have high domestic deposition (70-75%), others more dispersed

**Natural vegetation coverage:**
- Countries with more natural/semi-natural vegetation have higher impacts per kg
- Nitrogen affects primarily natural ecosystems, not already-fertilized agricultural land

**Background deposition levels:**
- Non-linear dose-response: steeper MSA decline at low background deposition
- Countries with pristine conditions (low background N) have higher marginal impacts

### Example: High-Impact Countries

**Canada and Russia** have high NH3/NOx impact factors because:
1. Low background nitrogen deposition → steep dose-response curve
2. Large areas of natural vegetation affected
3. High share of emissions deposited domestically (70-75% per TM5-FASST)
4. Limited agricultural land (nitrogen deposition has full impact on natural areas)

**Western Europe and China** have lower impact factors due to:
1. High background deposition → flatter dose-response curve
2. Smaller share of natural vegetation (more agricultural land where N has no additional impact)
3. More transboundary transport (emissions deposited across multiple countries)

---

## 6. Calculation Methodology

### Overview

The calculation combines multi-regional input-output analysis (MRIO) with biodiversity impact factors to trace consumption-based biodiversity footprints. This uses the **pymrio** library for MRIO calculations.

### EXIOBASE Versions Used

**Two EXIOBASE versions are required:**

1. **EXIOBASE 2011 (IOT_2011_pxp)**: Used to calculate consumption structure
   - Provides the Leontief inverse (L matrix) showing how consumption drives production
   - Used for calculating shares/distribution of environmental stressors
   - Rationale: Stable economic structure for share calculations

2. **EXIOBASE 2019 (IOT_2019_pxp)**: Used for monetary impact factors
   - Provides most recent emission intensities (stressor/€)
   - Used to convert shares into actual monetary factors (stressor/€)
   - Rationale: Most up-to-date monetary values

### Implementation

See `notebooks/nox.ipynb` for the complete implementation of NOx and NH3 calculations.

### Five-Step Calculation Process

#### Step 1: DRorigin - Consumption-Based Accounting

**Goal:** Calculate the amount of driver (e.g., NOx emissions) occurring in each impact region i, sector k, driven by consumption in region j, sector k.

**Formula:**
```
DRorigin = diag(F) × L × Y_agg
```

Where:
- `F` = Satellite account (environmental stressor flows by region-sector)
- `diag(F)` = Diagonalized stressor matrix (makes stressor the "product")
- `L` = Leontief inverse from EXIOBASE 2011 (shows supply chain multipliers)
- `Y_agg` = Final demand aggregated by region
- Result: `D_cba` (consumption-based accounts matrix)

**Implementation details:**
1. Aggregate relevant EXIOBASE stressors (e.g., all NOx types → "NOx" category)
2. Create aggregated satellite account (e.g., `satellite_agg_nox`)
3. Diagonalize the stressor using `pymrio.diag_stressor()`
4. Calculate direct emission multipliers: `S = F / x` (stressor per unit output)
5. Calculate consumption-based accounts: `D_cba = S × L × Y_agg`

**Output:** `D_cba` matrix showing kg emissions in impact region i driven by consumption in region j

**Dimensions:**
- Rows: 49 regions × 200 sectors = 9,800 (impact locations)
- Columns: 49 regions × 200 sectors = 9,800 (consumption locations)

#### Step 2: DRshare - Normalize to Shares

**Goal:** Convert absolute amounts to shares, so each consumption column sums to 1.0.

**Formula:**
```
DRshare[i,j] = DRorigin[i,j] / Σ_i(DRorigin[i,j])
```

Each column represents: "What share of total environmental stressor driven by consumption in region j, sector k occurs in each impact region i?"

**Implementation:**
```python
columns = {}
for series_name, series in diag.D_cba.items():
    series_sum = series.sum()
    columns[series_name] = series / series_sum

dr_share = pd.DataFrame(columns)
```

**Output:** Normalized matrix where each column sums to exactly 1.0

**Interpretation:** If `DRshare["FI"]["Wheat"]["DE"]` = 0.023, then 2.3% of NOx emissions driven by Finnish wheat consumption occur in Germany.

#### Step 3: DRunit - Region Harmonization

**Goal:** Expand the 49 EXIOBASE regions to 234 IBIF countries by allocating ROW (rest of world) regions.

**Challenge:**
- EXIOBASE has 5 aggregate ROW regions: WA, WE, WF, WL, WM
- IBIF has 234 individual country impact factors
- Need to disaggregate ROW regions to individual countries

**Allocation method:**
1. Identify which countries are in IBIF but not in EXIOBASE (189 countries in ROW)
2. Map each ROW country to its ROW region (e.g., Marshall Islands → WA)
3. Divide the ROW region share evenly among all countries in that region:

```
DRunit[country] = DRshare[ROW_region] / Count(countries in ROW_region)
```

4. Remove the 5 ROW regions from both rows and columns
5. Add the 189 individual countries as new rows

**Implementation:**
```python
# Example for WA (Asia-Pacific ROW)
wa_factor = dr_share.loc["WA"] / len(row_asia_pacific_countries)

# Create multi-index for each ROW country
for region in row_asia_pacific_countries:
    idx = pd.MultiIndex.from_product([[region], wa_factor.index],
                                     names=['region', 'sector'])
    # Add to dr_unit with the allocated share
```

**Output:** Expanded matrix
- Rows: 234 regions × 200 sectors = 46,800 (all IBIF countries)
- Columns: 44 regions × 200 sectors = 8,800 (EXIOBASE countries minus ROW)

#### Step 4: DRfactor - Calculate Monetary Factors

**Goal:** Convert shares into actual stressor/€ impact factors by multiplying with emission intensities.

**Formula:**
```
DRfactor = DRunit × (F_2019 / x_2019)
```

Where:
- `F_2019` = Environmental stressor from EXIOBASE 2019 satellite account
- `x_2019` = Total output (€) from EXIOBASE 2019
- `F_2019 / x_2019` = Emission intensity (kg stressor per € output)

**Why EXIOBASE 2019?**
- Most recent monetary values
- Up-to-date emission intensities

**Implementation:**
```python
# Use 2019 satellite account for monetary intensities
satellite_cleaned = exio3_19.satellite_agg_nox.M.drop(columns=row_regions)
total = satellite_cleaned.loc["NOx"]  # Emission intensities (kg/€)
scalars = total.to_numpy()

# Multiply each column by its emission intensity
dr_factor = dr_unit * scalars
```

**Output:** Matrix in units of kg stressor (occurring in impact region i) per € spent in consumption region j, sector k

**Units:** kg NOx/€ (or kg NH3/€)

#### Step 5: MSA/€ - Apply IBIF Biodiversity Factors

**Goal:** Convert stressor amounts (kg/€) into biodiversity impacts (MSA-loss·km²·yr/€).

**Formula:**
```
MSA/€[j,k] = Σ_i (DRfactor[i,j,k] × IBIF[i])
```

Where:
- `IBIF[i]` = Country-specific impact factor for impact region i (MSA-loss·km²·yr/kg)
- Sum over all impact regions i

**Implementation:**
```python
# Load IBIF factors and convert to alpha-2 codes
ibif_nox = pd.read_csv("sources/msa/ibif_nox.csv")
ibif_nox["alpha2"] = ibif_nox["ISO3"].apply(convert_alpha3_to_alpha2)

# Reindex to match dr_factor rows (sorted by region)
ibif_reindexed = ibif_nox.set_index('alpha2').reindex(
    dr_factor.index.get_level_values(0).unique()
)

# Build characterization factor array (repeat 200 times for sectors)
cf = ibif_reindexed["impact_factor"].to_numpy()
cf = np.repeat(cf, 200)  # 234 countries × 200 sectors
cf = np.tile(cf, (dr_factor.shape[1], 1)).T  # Match matrix dimensions

# Element-wise multiplication
msa_matrix = dr_factor * cf

# Sum over impact regions (rows) to get total MSA/€ per consumption
msa_total = msa_matrix.sum(axis=0)  # Sum columns
```

**Output:** Final impact factors
- Dimensions: 44 regions × 200 sectors = 8,800 values
- Units: MSA-loss·km²·yr per €
- File: `csv/msa-nox.csv`

**Interpretation:** If `msa_total["FI"]["Wheat"]` = 6.68e-9, then consuming 1€ of Finnish wheat causes 6.68e-9 MSA-loss·km²·yr of biodiversity loss globally (summed across all impact regions where emissions are deposited).

### Key Implementation Notes

**Memory management:**
- Loading EXIOBASE L matrix is expensive (saved to `pickles/exio3_11_L.pickle` after first calculation)
- Calculations involve large matrices (~10,000 × 10,000)
- Notebook cells tagged with `# COMMON` must always be run

**Country code conversion:**
- EXIOBASE uses ISO alpha-2 (e.g., "FI")
- IBIF uses ISO alpha-3 (e.g., "FIN")
- Convert IBIF to alpha-2 at load time using `pycountry`
- Special handling for obsolete codes (e.g., "ANT" for Netherlands Antilles)

**Validation checks:**
1. All `DRshare` columns sum to 1.0 ± floating point error
2. All final MSA/€ values are non-negative
3. High-impact sectors (agriculture, energy) show expected high values

### Basic Formula

```
MSA-loss·km²·yr = kg_emissions × (MSA-loss·km²·yr·kg⁻¹)
```

### For Countries Directly in EXIOBASE

```
Impact_country = EXIOBASE_Emissions_country × IBIF_Factor_country
```

### For ROW Countries (in IBIF but not EXIOBASE)

```
Allocated_Emissions = EXIOBASE_ROW_Regional_Emissions / Count_ROW_Countries
Impact_country = Allocated_Emissions × IBIF_Factor_country
```

### Nitrogen Impact Calculation

Since all NH3 stressors map to the same `NH3_overall` factor and all NOx stressors map to the same `NOx_overall` factor, sum the stressors first, then multiply by the impact factor:

**Method 1 (efficient):**
```
Total_NH3_Emissions = Σ(all 4 NH3 stressor emissions from EXIOBASE)
Total_NOx_Emissions = Σ(all 26 NOx stressor emissions from EXIOBASE)

NH3_Impact = Total_NH3_Emissions × IBIF_NH3_overall_factor
NOx_Impact = Total_NOx_Emissions × IBIF_NOx_overall_factor

Total_Nitrogen_Impact = NH3_Impact + NOx_Impact
```

**Method 2 (mathematically equivalent):**
```
NH3_Impact = Σ(NH3_stressor_i × IBIF_NH3_overall) for i = 1 to 4
NOx_Impact = Σ(NOx_stressor_j × IBIF_NOx_overall) for j = 1 to 26
Total_Nitrogen_Impact = NH3_Impact + NOx_Impact
```

Method 1 is recommended for computational efficiency.

---

## 7. Future Mappings

The following IBIF pressures are documented but not yet mapped to EXIOBASE.

### 7.1 Climate Change (CO2)

**IBIF factor**: `CO2_overall` (MSA-loss·km²·yr·kg⁻¹ CO2)

**Potential EXIOBASE mapping**:
- All CO2 stressors from EXIOBASE
- Potentially include CH4, N2O using IPCC GWP conversion factors (Table 3 in IBIF paper)

**Considerations**:
- CO2 impacts are global (affects climate worldwide)
- IBIF uses 100-year time horizon for climate impacts
- Different time horizons require different conversion factors

### 7.2 Land Use

**IBIF factors**:
- `HL_Cr_overall`: Cropland habitat loss (MSA-loss·km²·km⁻²)
- `HL_Pa_overall`: Pasture habitat loss (MSA-loss·km²·km⁻²)
- `HL_Ur_overall`: Urban habitat loss (MSA-loss·km²·km⁻²)
- `HL_Pl_overall`: Forest plantation habitat loss (MSA-loss·km²·km⁻²)
- `HF_LU_overall`: Habitat fragmentation, aggregate across all land types (MSA-loss·km²·km⁻²)

**Potential EXIOBASE mapping**:
- EXIOBASE land use satellite accounts contain land occupation data by product/sector
- Map cropland categories to `HL_Cr_overall`
- Map pasture categories to `HL_Pa_overall`
- Map urban/infrastructure to `HL_Ur_overall`
- Map forestry plantations to `HL_Pl_overall`
- `HF_LU_overall` applied proportionally to all land types based on area

**Considerations**:
- Land use units: km²·yr (area × time)
- IBIF fragmentation is aggregate - depends on spatial pattern of ALL land use combined
- Requires understanding EXIOBASE land use satellite account structure

### 7.3 Roads

**IBIF factors**:
- `HF_R_overall`: Habitat fragmentation by roads (MSA-loss·km²·km⁻¹)
- `HD_R_overall`: Habitat disturbance by roads (MSA-loss·km²·km⁻¹)

**Calculation method** (from IBIF paper, Equation 7):

```
Impact_roads_per_sector = BIFR × Total_Road_Length × (Sector_Fuel_Use / Total_Fuel_Use)
```

Where:
- `BIFR` = IBIF road factor for the country (MSA-loss·km²·km⁻¹)
- `Total_Road_Length` = Country total road length from GRIP database (types 1-3 only)
- `Sector_Fuel_Use` = Transport fuel consumption for specific sector (MJ·yr⁻¹)
- `Total_Fuel_Use` = Total transport fuel consumption across all sectors (MJ·yr⁻¹)

**Additional data required**:
- GRIP (Global Road Inventory Project) database for road lengths
- Transport fuel use data from EXIOBASE or OECD

**Considerations**:
- Roads only affect vertebrates (birds & mammals), not plants
- Assumes fuel use is proportional proxy for road use intensity
- Impact zone extends 5 km from roads
- Requires data beyond EXIOBASE stressor extensions

---

## 8. Data Sources

### IBIF Impact Factors

**Location**: `sources/msa/`

**Current nitrogen pollution factors**:
- `ibif_nh3.csv`: NH3 impact factors (234 countries)
- `ibif_nox.csv`: NOx impact factors (234 countries)

**Format**:
```csv
ISO3,impact_factor
AFG,3.9e-07
ALB,3.9e-07
...
```

**Future factors**:
- `ibif_co2.csv`: CO2/climate change
- `ibif_cropland_loss.csv`: Cropland habitat loss
- `ibif_pasture_loss.csv`: Pasture habitat loss
- `ibif_urban_loss.csv`: Urban habitat loss
- `ibif_forestplantations_loss.csv`: Forest plantation habitat loss
- `ibif_land_fragmentation.csv`: Land use fragmentation (aggregate)

### EXIOBASE Data

**Version**: TBD (recommend 3.8.2 for consistency)

**Required components**:
- Environmental extensions (stressor data)
- Monetary input-output tables
- Land use satellite accounts (for future land use mapping)

### ROW Region Definitions

**Location**: `arguments.json` (project root)

**Structure**:
```json
{
  "row_region_mappings": {
    "row_eu": {"AD": "Andorra", "AL": "Albania", ...},  // 22 countries
    "row_asia_pacific": {"MH": "Marshall Islands", "MN": "Mongolia", ...},  // 54 countries
    "row_africa": {"TD": "Chad", "MW": "Malawi", "ZW": "Zimbabwe", ...},  // 58 countries
    "row_america": {"BO": "Bolivia", "PY": "Paraguay", "UY": "Uruguay", ...},  // 54 countries
    "row_middle_east": {"JO": "Jordan", "LB": "Lebanon", "YE": "Yemen", ...}  // 16 countries
  }
}
```

**Total**: 204 ROW country mappings defined

### EXIOBASE Stressor Groupings

**Location**: `arguments.json`

**Structure**:
```json
{
  "exiobase_grouping_patterns": {
    "nitrogen_nh3": {
      "NH3 - combustion - air": "NH3",
      ...
    },
    "nitrogen_nox": {
      "NOx - combustion - air": "NOx",
      ...
    }
  }
}
```

---

## 9. References

**IBIF Dataset and Methodology**:
Schipper, A.M., van der Marel, M., Bakkenes, M. et al. Impact factors for quantifying country-level terrestrial biodiversity intactness footprints (IBIF). Sci Data 12, 1660 (2025). https://doi.org/10.1038/s41597-025-05946-1

**GLOBIO Model**:
Schipper, A.M. et al. Projecting terrestrial biodiversity intactness with GLOBIO 4. Global Change Biology 26, 760-771 (2020).

**Atmospheric Transport Model**:
Van Dingenen, R. et al. TM5-FASST: a global atmospheric source-receptor model for rapid impact analysis of emission changes on air quality and short-lived climate pollutants. Atmospheric Chemistry and Physics 18, 16173-16211 (2018).

**EXIOBASE**:
Stadler, K. et al. EXIOBASE 3: Developing a time series of detailed environmentally extended multi-regional input-output tables. Journal of Industrial Ecology 22, 502-515 (2018).

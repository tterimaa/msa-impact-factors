# IBIF Column Mapping

Mapping from IBIF v2.0 Excel columns to cleaned CSV output files.

**Country Code Column:** `ISO3`

**Source Sheets:**
- `BIFs per pressure`: Aggregate impact factors per environmental pressure
- `BIFs per direct driver`: Impact factors split by GLOBIO direct drivers (HL, HF, HD)

## Column Naming Convention

From 'BIFs per direct driver' sheet:
- **HL** = Habitat Loss
- **HF** = Habitat Fragmentation
- **HD** = Habitat Disturbance
- **_Cr** = Cropland
- **_Pa** = Pasture
- **_Pl** = Plantation forest
- **_Ur** = Urban
- **_Mi** = Mines
- **_LU** = Land Use (aggregate across all types)
- **_R** = Roads
- **_overall** = Combined species group (arithmetic mean of plants + birds & mammals)

## Columns Used for MSA/€ Calculation

| Category | IBIF Column | Sheet | Output File | IPBES Driver |
|----------|-------------|-------|-------------|---------------|
| climate_co2 | `CO2_overall` | pressure | ibif_co2.csv | Climate Change |
| nitrogen_nox | `NOx_overall` | pressure | ibif_nox.csv | Pollution → Nitrogen deposition |
| nitrogen_nh3 | `NH3_overall` | pressure | ibif_nh3.csv | Pollution → Nitrogen deposition |
| land_cropland_loss | `HL_Cr_overall` | direct | ibif_cropland_loss.csv | Land Use → Cropland → Habitat loss |
| land_pasture_loss | `HL_Pa_overall` | direct | ibif_pasture_loss.csv | Land Use → Pasture → Habitat loss |
| land_urban_loss | `HL_Ur_overall` | direct | ibif_urban_loss.csv | Land Use → Urban → Habitat loss |
| land_forestplantations_loss | `HL_Pl_overall` | direct | ibif_forestplantations_loss.csv | Land Use → Forest plantations → Habitat loss |
| land_fragmentation_aggregate | `HF_LU_overall` | direct | ibif_land_fragmentation.csv | Land Use → All types → Fragmentation (aggregate) |

## Important Note on Fragmentation

**Habitat Fragmentation** in IBIF is calculated as an aggregate impact across all land use types (cropland, pasture, urban), not per land type. This is because fragmentation depends on the spatial pattern of ALL land use combined, which determines patch sizes of remaining natural habitat.

The `HF_LU_overall` factor represents the total fragmentation impact per unit of land use area. During calculation, this should be applied proportionally to each land type based on their areas.

## Columns Excluded (Conservative Mapping)

| Category | IBIF Column | Reason |
|----------|-------------|--------|
| land_mines_loss | `HL_Mi_overall` | No clear EXIOBASE mapping for mining areas |
| land_disturb_aggregate | `HD_LU_overall` | Disturbance by mines - no EXIOBASE mapping |
| roads_frag | `HF_R_overall` | Requires road length data not in EXIOBASE |
| roads_disturb | `HD_R_overall` | Requires road length data not in EXIOBASE |

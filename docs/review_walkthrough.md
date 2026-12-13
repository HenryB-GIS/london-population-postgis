# From one population estimate to a map

## What does one row mean?

In the [population table](../sql/01_schema.sql), the row `E01000907, ar1, 2001, 1519` records the estimated **1,519 residents** of Camden 001A across all ages in 2001.

The area code appears in 14 rows because each neighbourhood has seven age categories for each of two years. The combination of area, category and year identifies one observation. The primary key prevents a second count for the same combination. A separate [check against the source](../scripts/check_map_export.py) tests the value itself.

## From rows to boroughs

For the borough totals, the [SQL queries](../sql/03_queries.sql) use the all-ages count. Adding all seven categories would count a 35-year-old three times, once in the 30–44 age band, once in the working-age total and once in the all-ages total.

Hackney grew from 207,246 to 257,379 residents. Dividing the increase of 50,133 by the original 207,246 gives 24.19%. Averaging neighbourhood percentages would give a small neighbourhood the same weight as a large one.

## From codes to polygons

Every neighbourhood’s interior point fell in the borough identified by its code. A second check found that 86 neighbourhood polygons extended beyond the separately supplied borough outlines. Both findings can hold because the interior point describes just one location.

The calculations keep the recorded borough assignments and the original statistical areas. Clipping a polygon would change the area without telling us how many residents lived in the piece removed. [Inspect the boundary comparison](validation.md#how-the-boundaries-differ).

## Reproduce the map

Use the [finished map](../results/population-change.pdf) and [class counts](methods.md#reading-the-map) as references. Open `london.lsoa_change` from PostGIS in QGIS, or load `data/input/lsoas.csv` with the `wkt_27700` geometry field and EPSG:27700. Join the generated `results/lsoa_change.csv` on `geo_id`. Check that all 277 areas have a value.

Classify the change in percent with upper bounds of 0, 10, 25, 50 and 100 and an open upper class. Use `london.mapped_outline` or dissolve the mapped areas by `borough_code` for the two outlines. Label them with the borough names. Ignore any population attributes inherited by the dissolve. [Why the separate borough file differs](validation.md#how-the-boundaries-differ).

The inset uses the [GLA statistical borough boundaries](data_provenance.md#source-chain) for Greater London. Highlight Camden and Hackney. These additional locator geometries are separate from the two-borough sample.

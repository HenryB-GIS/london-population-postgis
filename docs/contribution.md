# Original work and portfolio revisions

## Original coursework, May 2024

Henry Briscoe's UNIGIS Geodatabase Management assignments 4–5 included importing London boundaries through QGIS, choosing geographic primary keys, designing Geography/Age/Year/Population tables, reshaping a spreadsheet, and writing population and spatial queries. The report records debugging the difference between longitude/latitude and projected coordinates.

The original report explicitly acknowledged ChatGPT assistance with the pandas reshaping script and some spatial SQL. The surviving [original script](../archive/original_reshape_2024.py) retains its 2024 logic. A placeholder replaces the original local workbook path for privacy. It is historical code, not the current entry point. The full report and course assignment instructions remain private.

## Portfolio revision, December 2026

AI assistance was used extensively to recover and audit source files, select and package the sample, implement the revised loader and SQL, add tests, and draft documentation. Henry requested and directed the portfolio work. Henry created the QGIS map, including the Greater London locator, classification and layout. The exported map was checked against the data with AI assistance. He reviewed the population key, age categories, aggregation and boundary checks.

| Element | Original evidence | Portfolio revision |
| --- | --- | --- |
| Population model | Geography/Age/Year/Population, composite key and foreign keys | Retained; added non-negative counts and typed, validated geometry |
| Reshaping | AI-assisted pandas/xlrd script, four surviving CSV exports | Standard-library loader with explicit sample headers and fail-fast checks |
| Geographic relationships | Imported boundary layers, identified geographic keys | Codes used for aggregation; representative-point join checks their spatial consistency |
| Population queries | Hackney census total and borough percentages | Two-borough change and age-share queries; census and mid-year estimates kept distinct |
| Spatial SQL | Crime/restaurant/road examples in the report | Focused borough consistency check; no connectivity or routing claims |
| Validation | Reported outputs and screenshots | Source-to-export comparison, SQL assertions, malformed-input and boundary edge cases |

The modern implementation is a documented reconstruction and extension. It is not a claim that the original submission was a turnkey software package or that Henry wrote every revised line unaided.

## Corrections carried forward

Numeric percentages use `100.0` and `NULLIF` to avoid integer division and zero-denominator failures. The geography table records census population once, separately from the many age/year observations, so a join cannot multiply census totals unnoticed. Overlapping age categories are identified explicitly. CRS assignment labels known coordinates; it is not called reprojection. The original A306 proximity exercise is excluded because proximity alone cannot establish road-network connectivity.

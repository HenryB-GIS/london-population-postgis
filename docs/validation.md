# Validation record

Checks from 9–13 December 2026.

## Completed source and Python checks

- Recovered the original pandas script and four exported tables.
- Compared all 439,985 population values against the archived wide CSV: zero mismatches.
- Checked keys, missing and negative counts, age-partition totals and geographic code coverage.
- Selected 277 LSOAs, two boroughs, seven age categories and two years: 3,878 observations.
- Ran the revised standard-library preparation script successfully.
- Passed seven malformed-input unit tests: duplicate keys, empty input, fractional, negative and missing counts, inconsistent age totals, and unexpected headers.
- Calculated the committed borough reference totals independently with Python integer sums and Decimal rounding.

### Rebuilding from the private archive

On 13 December an AI-assisted check ran the [optional archive extractor](../scripts/extract_coursework_sample.py) with Python 3.11 in optimised mode in a new temporary directory. The three input CSVs, reference borough summary, original reshape script and checksum manifest all matched the six private archival files byte for byte. The copy here replaces the local workbook path in the historical script with a placeholder. The check covered the two selected years and boroughs. It required no changes to the working map files.

[Six synthetic tests](../tests/test_extract.py) exercise the selection, key uniqueness, missing and unexpected cells, count parsing, age totals and output location without any archived data. The extract step is separate from the self-contained database load.

## Database checks passed

Executed the schema, load, queries and assertions on **PostgreSQL 16.2 / PostGIS 3.4.1**, GEOS 3.12.1, in an isolated offline single-user backend on Windows. The psql `\ir` commands were expanded, and client `\copy` commands were translated into SQL `COPY` with absolute paths for this check. No user's existing database was used.

- All 3,878 observations loaded with complete area/age/year coverage.
- SQL borough summary matched the independently aggregated reference, in both directions.
- All **277 of 277** representative-point assignments matched the recorded borough, with exactly one match each.
- Orphan and duplicate population keys, negative counts and a wrong geometry SRID were rejected.
- A synthetic point on a shared polygon boundary produced two matches, demonstrating why ambiguity must be exposed.
- Non-integer percentage arithmetic returned the expected one-third percentage.
- Output CSVs were generated successfully; database transaction completed without errors.

## Full client workflow

[View the public workflow runs](https://github.com/HenryB-GIS/london-population-postgis/actions/workflows/validate.yml).

The initial end-to-end check ran before publication. The Linux runner used Python 3.12.3, a PostgreSQL 16.16 client/server and PostGIS 3.7.0 (GEOS 3.15.1). It executed the actual preparation script, seven Python tests, `psql -X -v ON_ERROR_STOP=1 -f sql/run.sql`, all SQL assertions, and the exported/reference CSV comparison. All passed, including 277 of 277 borough assignments. This tests the real client meta-commands as well as SQL execution.

## Limits

The local Windows execution environment could not establish a TCP client connection to its temporary server. This did not prevent the independent GitHub run above from completing. A successful CI run is not proof of every local authentication or installation configuration.

No claim is made that the original XLS-based script was rerun on its original software environment. Source consistency checks cannot establish the truth of historical demographic counts. Geometry validity and representative-point assignment do not establish full polygon-topology correctness. The SQL is not a performance or production deployment benchmark.

## Neighbourhood export

A join can preserve borough totals while attaching the wrong percentage to an individual neighbourhood. After the SQL export, run `python scripts/check_map_export.py`. This read-only check independently reads the original wide table, the polygon IDs and the borough lookup. It checks unique IDs and recalculates both population values, signed differences and percentage changes for each area. Rounding follows the SQL numeric calculation, including ties and undefined change from a zero base. A test swaps two percentages while keeping both IDs intact.

For the supplied 277 areas the range is −39.23% to +614.42%. There were 34 declines, one unchanged area (Hackney 004D) and 242 increases. For upper bounds of 0, 10, 25, 50 and 100 percent, inclusive, the six map classes contain 35, 73, 89, 52, 19 and 9 areas. These are the [map classes](methods.md#reading-the-map). The automated check covers the exported table.

On 13 December 2026 a separate check of the working QGIS GeoPackage matched all 277 unique area codes, names, boroughs, both population counts, absolute changes and percentages to the export. Every area geometry matched the bundled geometry. The two mapped outlines had zero area difference from the corresponding unions. The QGIS renderer used the joined percentage field and the five class breaks above. These checks cover the saved map inputs and settings. The private QGIS working files are excluded.

## How the boundaries differ

The point check asks whether a neighbourhood's representative location agrees with its borough label. The polygon check asks whether the entire shape fits. Both can give valid answers to their respective questions.

| Borough | Neighbourhoods | Extend outside | More than 1 m² outside | Neighbourhood union only (m²) | Borough only (m²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Camden | 133 | 38 | 38 | 37,511.50 | 39,973.36 |
| Hackney | 144 | 48 | 45 | 54,118.56 | 36,778.58 |

The last two columns measure the parts present in only one of the two layers. The first uses the union of each borough's neighbourhoods, so overlapping features would count only once. The second reverses the comparison. The greatest proportion lying outside its borough was 3.58% for Hackney 002D. These are differences between two stored representations. They do not measure displaced residents or determine which line is more accurate.

```sql
SELECT * FROM london.boundary_comparison ORDER BY borough_name;
SELECT geo_name, outside_m2, outside_percent
FROM london.neighbourhood_edges
WHERE NOT fully_covered
ORDER BY outside_percent DESC, geo_id
LIMIT 5;
```

A separate calculation read both WKT files with Shapely 2.0.2 and GEOS 3.11.2. The database checks compare against those counts and areas, allowing 0.1 m² for differences in overlay arithmetic. Both tools use GEOS. A synthetic square demonstrates why an interior point can agree while 10% of its polygon extends outside.

Use the dissolved neighbourhoods for an outline that follows the displayed map. Keep the separately supplied borough polygons for the comparison and the recorded codes for population aggregation.

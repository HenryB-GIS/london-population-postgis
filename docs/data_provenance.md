# Data provenance and reuse

## Source chain

The bundled sample was extracted on 9 December 2026 from the files Henry used in his 2024 UNIGIS coursework. It is an archived historical snapshot, not a fresh download. The source families are the Greater London Authority's LSOA Atlas and statistical boundary collection. Their official catalogue pages were checked on 9 December 2026 and list Open Government Licence v2. The current downloadable files have not been claimed to be byte-identical to the coursework copies.

- [GLA LSOA Atlas](https://data.london.gov.uk/dataset/lsoa-atlas-2n8zy): population estimates and 2011 census information; this example uses the post-2011 LSOA geography.
- [GLA statistical GIS boundaries](https://data.london.gov.uk/dataset/statistical-gis-boundary-files-for-london-20od9): 2011 geographic boundaries. The catalogue notes that small-area boundaries are generalised.
- [Boundary terms and attribution](https://data.london.gov.uk/download/20od9/48b7b58a-6919-4112-858e-ded852430c71/Geography-licensing.pdf).
- [Open Government Licence v2](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/2/).

The locator inset in the [map](../results/population-change.pdf) uses the GLA London borough boundaries excluding mean high water. It highlights Camden and Hackney among the 33 areas. The locator layer is separate from the archived population analysis.

## Bundled files

| File | Derivation |
| --- | --- |
| `data/input/population_wide.csv` | Camden/Hackney subset of the original normalised export, pivoted to labelled columns for 2001 and 2013; all seven age categories retained |
| `data/input/lsoas.csv` | Selected Assignment 5 LSOA codes, names, borough codes, census count and WKT geometry; other demographic attributes omitted |
| `data/input/boroughs.csv` | Camden and Hackney borough codes, names and WKT geometry from Assignment 5 |
| `data/checksums.json` | SHA256 hashes of the three exact bundled extracts |
| `results/expected_borough_summary.csv` | Separate Python aggregation of recovered exports, used as the SQL reference |

No geometry simplification, repair, reprojection or coordinate rounding was added during extraction. Polygon geometries were wrapped as MultiPolygon where needed. Original data remained unchanged. The full 439,985-row recovered population export matched all corresponding values in the archived wide CSV. That verifies transformation consistency, not independent demographic accuracy.

The optional `scripts/extract_coursework_sample.py` records the extraction and independent reference aggregation. It needs the archived coursework folders and original exported tables, plus pyshp, Shapely and pyproj. Its `--coursework-root`, `--original-tables` and `--output` arguments identify those locations. Choose a new output directory outside both source trees. The historical script in this repository uses a placeholder in place of its original workbook path. The extractor reads the original population export with the Python CSV module and rejects duplicate or missing selected keys, fractional counts and inconsistent age totals before creating output. It is not required for the self-contained run from bundled inputs; the original archive is not redistributed.

The core change analysis uses mid-year estimates; `census_population_2011` is a separate census measure. Working-age overlaps three age bands, and all-ages overlaps every band. Neither belongs in a sum of the five disjoint categories.

## Attribution

Population data: Office for National Statistics, compiled in the Greater London Authority LSOA Atlas; supplied through UNIGIS coursework. Contains public sector information licensed under the Open Government Licence v2.0.

Boundary attribution, following the GLA catalogue wording:

Contains National Statistics data © Crown copyright and database right 2015.

Contains Ordnance Survey data © Crown copyright and database right 2015.

These notices refer to the attributed source collection; the material is historical and does not imply 2015 population observations. Source datasets retain their own terms. No licence for third-party course instructions, reports or unrelated source material is implied.

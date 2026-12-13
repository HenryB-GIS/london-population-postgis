# Population change in Camden and Hackney, 2001–2013

Hackney’s population grew by **24.19%** and Camden’s by **13.40%**. In nine neighbourhoods the estimated population more than doubled. All nine were in Hackney.

I mapped the change across 277 neighbourhoods in QGIS. The analysis uses historical mid-year estimates on fixed 2011 boundaries. Python reshapes the original spreadsheet data and PostGIS checks the geography behind the comparison.

[![Population change across 277 neighbourhoods in Camden and Hackney. All nine areas where the population more than doubled were in Hackney.](results/population-change.png)](results/population-change.pdf)

[Open the full-size PDF](results/population-change.pdf) · [Read the map as a table](docs/methods.md#reading-the-map) · [Data and attribution](docs/data_provenance.md#attribution)

I completed the original UNIGIS coursework in 2024 and created the map in 2026. The reproducible workflow, validation and documentation were developed with AI assistance. [What I did and what changed](docs/contribution.md) · [Follow one record through the database](docs/review_walkthrough.md)

## What this demonstrates

- **Relational modelling:** separate geography, age and year tables, with a composite population key and foreign keys.
- **Data preparation:** convert wide population columns into 3,878 observations; reject missing, duplicate and inconsistent records.
- **Spatial SQL:** typed British National Grid geometry, spatial indexes, and a borough assignment check that exposes ambiguous matches.
- **Careful interpretation:** distinguish census counts from mid-year estimates, use weighted percentages, and keep historical findings within their actual scope.

## Borough results

These are historical mid-year estimates in the archived source, not current population figures.

| Borough | 2001 | 2013 | Change | Share aged 65+, 2001 → 2013 |
| --- | ---: | ---: | ---: | ---: |
| Camden | 202,567 | 229,719 | +13.40% | 10.51% → 11.40% |
| Hackney | 207,246 | 257,379 | +24.19% | 9.13% → 7.12% |

The two boroughs show different age-structure trends, but this comparison does not explain their causes. It is not a London-wide ranking. [Reference results](results/expected_borough_summary.csv) · [Validation and limitations](docs/validation.md).

### Which neighbourhood grew most?

It depends on the measure. Hackney 028E had the largest **percentage** increase, from 215 to 1,536 residents (+614.42%). Hackney 023F had the largest **absolute** increase, gaining 1,485 residents. The difference matters when interpreting a percentage map with small starting populations.

[Check the neighbourhood export](scripts/check_map_export.py) · [See the validation method](docs/validation.md#neighbourhood-export)

### Why can all 277 borough codes agree while the outlines differ?

An interior point in every neighbourhood falls in its recorded borough. Checking the whole polygon tells a more precise story. **86 of 277** extend beyond the separately supplied borough boundary, including three by less than a square metre. Even the largest relative discrepancy covers only 3.58% of that neighbourhood. Population totals still use the recorded codes.

[Compare the boundaries](docs/validation.md#how-the-boundaries-differ) · [Inspect the spatial SQL](sql/03_queries.sql)

## Inspect or run

Start with the [schema](sql/01_schema.sql), [readable queries](sql/03_queries.sql), or [methods and model](docs/methods.md). No installation is needed to review them.

To run locally, use Python 3.11+ and PostgreSQL with PostGIS installed. Python uses only the standard library. Run these commands **from the repository root**, with your own PostgreSQL user/connection options where needed:

```sh
python scripts/prepare.py
python -m unittest discover -s tests -v
createdb london_portfolio
psql -X -v ON_ERROR_STOP=1 -d london_portfolio -f sql/run.sql
python scripts/check_map_export.py
```

Your database user must be able to create the PostGIS extension (or have an administrator install it in this new database first). `createdb` and `psql` must be on your PATH; Windows users can use their full PostgreSQL executable paths.

The SQL creates a `london` schema, loads the sample, checks results, then writes `results/borough_summary.csv` and `results/lsoa_change.csv`. It fails if the schema already exists; it never drops existing data. For a second run, use a different newly created database. Errors during the database build roll back its transaction. CSV exports happen after that transaction commits.

[View the automated database checks](https://github.com/HenryB-GIS/london-population-postgis/actions/workflows/validate.yml) · [Read the validation record](docs/validation.md)

The workflow prepares the sample, runs the Python tests, loads PostGIS and compares the results with an independent calculation. It also checks each neighbourhood against the original table.

Only the selected historical sample is bundled. Attribution is documented in [data provenance](docs/data_provenance.md).

## Background

I completed the original work for Geodatabase Management in the UNIGIS MSc programme at the University of Salzburg. It combined database design, spreadsheet reshaping and PostGIS queries. The portfolio edition makes a small part reproducible and adds explicit checks; it does not present the revised code as independently authored coursework.

[Portfolio](https://henryb-gis.github.io/) · [GitHub profile](https://github.com/HenryB-GIS)

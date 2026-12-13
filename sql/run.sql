-- Run psql from the repository root. -X ignores personal psql startup files.
\set ON_ERROR_STOP on
BEGIN;
\ir 01_schema.sql
\ir 02_load.sql
\ir 03_queries.sql
\ir 04_validate.sql
COMMIT;
\copy (SELECT * FROM london.borough_summary ORDER BY borough_code) TO 'results/borough_summary.csv' WITH (FORMAT csv, HEADER true)
\copy (SELECT geo_id,geo_name,borough_name,population_2001,population_2013,absolute_change,change_percent FROM london.lsoa_change ORDER BY change_percent DESC NULLS LAST,geo_id) TO 'results/lsoa_change.csv' WITH (FORMAT csv, HEADER true)
SELECT count(*) AS checked_lsoas,count(*) FILTER(WHERE agrees) AS matching_assignments FROM london.spatial_assignment_check;
SELECT * FROM london.boundary_comparison ORDER BY borough_name;
SELECT version(),postgis_full_version();

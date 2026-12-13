CREATE TEMP TABLE stage_borough (code text, name text, wkt text) ON COMMIT DROP;
\copy stage_borough FROM 'data/input/boroughs.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO london.borough
SELECT code,name,ST_GeomFromText(wkt,27700) FROM stage_borough;

CREATE TEMP TABLE stage_geo (code text, name text, borough text, census integer, wkt text) ON COMMIT DROP;
\copy stage_geo FROM 'data/input/lsoas.csv' WITH (FORMAT csv, HEADER true)
INSERT INTO london.geography
SELECT code,name,borough,census,ST_GeomFromText(wkt,27700) FROM stage_geo;

\copy london.age FROM 'data/generated/age.csv' WITH (FORMAT csv, HEADER true)
\copy london.year FROM 'data/generated/year.csv' WITH (FORMAT csv, HEADER true)
\copy london.population(geo_id,age_range_id,year,population) FROM 'data/generated/population.csv' WITH (FORMAT csv, HEADER true)
ANALYZE london.borough;
ANALYZE london.geography;
ANALYZE london.population;

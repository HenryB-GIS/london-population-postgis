-- Fails if this schema already exists. Never drops a user's existing data.
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA london;

CREATE TABLE london.borough (
    borough_code text PRIMARY KEY,
    borough_name text NOT NULL UNIQUE,
    geom geometry(MultiPolygon,27700) NOT NULL,
    CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
CREATE TABLE london.geography (
    geo_id text PRIMARY KEY,
    geo_name text NOT NULL,
    borough_code text NOT NULL REFERENCES london.borough,
    -- Census counts are distinct from the yearly mid-year estimates below.
    census_population_2011 integer NOT NULL CHECK (census_population_2011 >= 0),
    geom geometry(MultiPolygon,27700) NOT NULL,
    CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom))
);
CREATE TABLE london.age (
    age_range_id text PRIMARY KEY,
    age_range text NOT NULL UNIQUE,
    is_partition boolean NOT NULL
);
CREATE TABLE london.year (
    year smallint PRIMARY KEY CHECK (year BETWEEN 1900 AND 2100)
);
CREATE TABLE london.population (
    geo_id text REFERENCES london.geography,
    age_range_id text REFERENCES london.age,
    year smallint REFERENCES london.year,
    population integer NOT NULL CHECK (population >= 0),
    PRIMARY KEY (geo_id,age_range_id,year)
);
CREATE INDEX borough_geom_gix ON london.borough USING gist(geom);
CREATE INDEX geography_geom_gix ON london.geography USING gist(geom);
CREATE INDEX geography_borough_idx ON london.geography(borough_code);

-- Typed geometry columns validate SRID and shape type at load time.
-- The sample is already British National Grid; assigning 27700 here labels
-- known metre coordinates. It does NOT reproject longitude/latitude.

-- Q1: How did the two boroughs' mid-year populations and age structures change?
-- Sum counts first; never average LSOA percentages or sum overlapping age groups.
CREATE VIEW london.borough_summary AS
WITH counts AS (
    SELECT g.borough_code,
      sum(p.population) FILTER (WHERE p.year=2001 AND p.age_range_id='ar1') AS n01,
      sum(p.population) FILTER (WHERE p.year=2013 AND p.age_range_id='ar1') AS n13,
      sum(p.population) FILTER (WHERE p.year=2001 AND p.age_range_id='ar6') AS old01,
      sum(p.population) FILTER (WHERE p.year=2013 AND p.age_range_id='ar6') AS old13
    FROM london.population p JOIN london.geography g USING(geo_id)
    GROUP BY g.borough_code
), census AS (
    -- Aggregate separately so the population join cannot multiply census counts.
    SELECT borough_code,count(*) AS lsoa_count,sum(census_population_2011) AS census_population_2011
    FROM london.geography GROUP BY borough_code
)
SELECT b.borough_code,b.borough_name,c.lsoa_count,
    n01 AS population_2001,n13 AS population_2013,n13-n01 AS absolute_change,
    round(100.0*(n13-n01)/nullif(n01,0),2) AS change_percent,
    round(100.0*old01/nullif(n01,0),2) AS age65_share_2001,
    round(100.0*old13/nullif(n13,0),2) AS age65_share_2013,
    c.census_population_2011
FROM counts JOIN london.borough b USING(borough_code) JOIN census c USING(borough_code);

-- Q2: Does a representative interior point agree with the recorded borough code?
-- Count ALL matches: do not hide ambiguous boundary matches with LIMIT 1.
-- This is a label-consistency check, not a proof of complete polygon containment.
CREATE VIEW london.spatial_assignment_check AS
SELECT g.geo_id,g.borough_code AS recorded_borough,
       count(b.borough_code) AS spatial_matches,
       min(b.borough_code) AS matched_borough,
       count(b.borough_code)=1 AND min(b.borough_code)=g.borough_code AS agrees
FROM london.geography g
LEFT JOIN london.borough b ON ST_Covers(b.geom,ST_PointOnSurface(g.geom))
GROUP BY g.geo_id,g.borough_code;

-- Q3: Which neighbourhoods had the largest change? This is a descriptive
-- two-borough historical sample, not a London-wide ranking or causal analysis.
CREATE VIEW london.lsoa_change AS
SELECT g.geo_id,g.geo_name,b.borough_name,
       a.population AS population_2001,z.population AS population_2013,
       z.population-a.population AS absolute_change,
       round(100.0*(z.population-a.population)/nullif(a.population,0),2) AS change_percent,
       g.geom
FROM london.geography g JOIN london.borough b USING(borough_code)
JOIN london.population a ON a.geo_id=g.geo_id AND a.age_range_id='ar1' AND a.year=2001
JOIN london.population z ON z.geo_id=g.geo_id AND z.age_range_id='ar1' AND z.year=2013;

-- Q4: Does the complete neighbourhood fit inside its recorded borough?
-- Use the original polygons in metres. Do not clip them or reassign people.
CREATE VIEW london.neighbourhood_edges AS
SELECT g.geo_id,g.geo_name,g.borough_code,
       ST_Covers(b.geom,g.geom) AS fully_covered,
       d.outside_m2,
       100.0*d.outside_m2/NULLIF(ST_Area(g.geom),0) AS outside_percent
FROM london.geography g JOIN london.borough b USING (borough_code)
CROSS JOIN LATERAL (
    SELECT ST_Area(ST_Difference(g.geom,b.geom)) AS outside_m2
) d;

-- Cartographic outline of the areas shown. No inherited population columns.
CREATE VIEW london.mapped_outline AS
SELECT g.borough_code,b.borough_name,
       ST_Multi(ST_Union(g.geom))::geometry(MultiPolygon,27700) AS geom
FROM london.geography g JOIN london.borough b USING (borough_code)
GROUP BY g.borough_code,b.borough_name;

-- Measure both directions on the union to avoid counting any overlap twice.
CREATE VIEW london.boundary_comparison AS
WITH edges AS (
    SELECT borough_code,count(*) AS areas,
           count(*) FILTER (WHERE NOT fully_covered) AS extending_beyond,
           count(*) FILTER (WHERE outside_m2>1) AS over_one_m2,
           max(outside_percent) AS max_outside_percent
    FROM london.neighbourhood_edges GROUP BY borough_code
)
SELECT m.borough_name,e.areas,e.extending_beyond,e.over_one_m2,
       round(e.max_outside_percent::numeric,2) AS max_outside_percent,
       round(ST_Area(ST_Difference(m.geom,b.geom))::numeric,2) AS neighbourhood_only_m2,
       round(ST_Area(ST_Difference(b.geom,m.geom))::numeric,2) AS borough_only_m2
FROM london.mapped_outline m
JOIN london.borough b USING (borough_code)
JOIN edges e USING (borough_code);

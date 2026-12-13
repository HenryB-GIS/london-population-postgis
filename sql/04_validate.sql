CREATE TEMP TABLE expected_summary (
 borough_code text,borough_name text,lsoa_count bigint,population_2001 bigint,
 population_2013 bigint,absolute_change bigint,change_percent numeric,
 age65_share_2001 numeric,age65_share_2013 numeric,census_population_2011 bigint
) ON COMMIT DROP;
\copy expected_summary FROM 'results/expected_borough_summary.csv' WITH (FORMAT csv, HEADER true)

DO $$
BEGIN
 IF (SELECT count(*) FROM london.geography)<>277 OR
    (SELECT count(*) FROM london.population)<>3878 THEN
    RAISE EXCEPTION 'Unexpected sample dimensions'; END IF;
 IF EXISTS ((SELECT * FROM london.borough_summary EXCEPT SELECT * FROM expected_summary)
    UNION ALL (SELECT * FROM expected_summary EXCEPT SELECT * FROM london.borough_summary)) THEN
    RAISE EXCEPTION 'SQL results differ from independently aggregated Python reference'; END IF;
 IF EXISTS (SELECT 1 FROM london.spatial_assignment_check WHERE agrees IS DISTINCT FROM true) THEN
    RAISE EXCEPTION 'Missing, ambiguous or disagreeing borough assignment'; END IF;
 IF EXISTS (
    SELECT 1 FROM london.population p JOIN london.age a USING(age_range_id)
    GROUP BY p.geo_id,p.year
    HAVING sum(p.population) FILTER(WHERE a.is_partition) <>
           max(p.population) FILTER(WHERE p.age_range_id='ar1')
 ) THEN RAISE EXCEPTION 'Disjoint age groups do not sum to total'; END IF;
 -- Check the full key grid: matching row count alone cannot show completeness.
 IF EXISTS (SELECT g.geo_id,a.age_range_id,y.year FROM london.geography g
    CROSS JOIN london.age a CROSS JOIN london.year y
    EXCEPT SELECT geo_id,age_range_id,year FROM london.population) THEN
    RAISE EXCEPTION 'Population key grid incomplete'; END IF;
END $$;

-- Behaviour tests: each failing insert is rolled back inside its exception block.
DO $$
BEGIN
 BEGIN
  INSERT INTO london.population VALUES ('not-a-geography','ar1',2001,1);
  RAISE EXCEPTION 'Foreign key accepted an orphan';
 EXCEPTION WHEN foreign_key_violation THEN NULL; END;
 BEGIN
  INSERT INTO london.population SELECT * FROM london.population LIMIT 1;
  RAISE EXCEPTION 'Composite key accepted a duplicate';
 EXCEPTION WHEN unique_violation THEN NULL; END;
 BEGIN
  UPDATE london.population SET population=-1 WHERE geo_id=(SELECT min(geo_id) FROM london.geography);
  RAISE EXCEPTION 'Negative population accepted';
 EXCEPTION WHEN check_violation THEN NULL; END;
 BEGIN
  UPDATE london.geography SET geom=ST_SetSRID(geom,4326) WHERE geo_id=(SELECT min(geo_id) FROM london.geography);
  RAISE EXCEPTION 'Wrong SRID accepted';
 EXCEPTION WHEN invalid_parameter_value THEN NULL; END;
END $$;

-- Explicitly synthetic edge case: a shared-boundary point belongs to both
-- polygons under ST_Covers. A point join must expose, not silently choose, a match.
DO $$
DECLARE matches integer;
BEGIN
 SELECT count(*) INTO matches FROM (VALUES
  (ST_MakeEnvelope(0,0,10,10,27700)),(ST_MakeEnvelope(10,0,20,10,27700))) t(geom)
 WHERE ST_Covers(geom,ST_SetSRID(ST_Point(10,5),27700));
 IF matches<>2 THEN RAISE EXCEPTION 'Unexpected boundary behaviour'; END IF;
 IF round(100.0*1/3,2)<>33.33 THEN RAISE EXCEPTION 'Ratio calculation failed'; END IF;
END $$;

-- Expected from a separate Shapely 2.0.2 read of the bundled WKT.
-- Both implementations use GEOS. Allow small differences in overlay arithmetic.
DO $$
BEGIN
 IF (SELECT count(*) FROM london.neighbourhood_edges)<>277 OR
    (SELECT count(*) FROM london.mapped_outline)<>2 OR
    EXISTS (SELECT 1 FROM london.mapped_outline
            WHERE NOT ST_IsValid(geom) OR ST_IsEmpty(geom)) THEN
    RAISE EXCEPTION 'Missing neighbourhoods or invalid display outlines'; END IF;
 IF EXISTS (
    WITH expected(name,n,extending,over_one,max_pct,area_a,area_b) AS (
      VALUES ('Camden',133,38,38,1.88,37511.50,39973.36),
             ('Hackney',144,48,45,3.58,54118.56,36778.58)
    )
    SELECT 1 FROM expected e FULL JOIN london.boundary_comparison c
      ON c.borough_name=e.name
    WHERE c.areas IS DISTINCT FROM e.n
       OR c.extending_beyond IS DISTINCT FROM e.extending
       OR c.over_one_m2 IS DISTINCT FROM e.over_one
       OR c.max_outside_percent IS DISTINCT FROM e.max_pct
       OR abs(c.neighbourhood_only_m2-e.area_a)>0.1
       OR abs(c.borough_only_m2-e.area_b)>0.1
 ) THEN RAISE EXCEPTION 'Boundary comparison differs from the archived sample'; END IF;
 -- A representative point can pass even when 10 percent of the area lies outside.
 IF NOT EXISTS (
   SELECT 1 FROM (VALUES (ST_MakeEnvelope(0,0,9,10,27700),
                          ST_MakeEnvelope(0,0,10,10,27700))) t(outer_geom,area_geom)
   WHERE ST_Covers(outer_geom,ST_PointOnSurface(area_geom))
     AND NOT ST_Covers(outer_geom,area_geom)
     AND ST_Area(ST_Difference(area_geom,outer_geom))=10
 ) THEN RAISE EXCEPTION 'Point versus polygon test failed'; END IF;
END $$;

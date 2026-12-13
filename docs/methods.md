# Method and data model

The sample contains every 2011 LSOA (Lower Layer Super Output Area) for Camden and Hackney in the archived coursework layers: 133 and 144 respectively. The two boroughs were chosen to keep the example small and retain Hackney from the original exercise, before comparing their outputs. All seven source age categories and two endpoint years are retained.

```mermaid
erDiagram
    BOROUGH ||--o{ GEOGRAPHY : contains
    GEOGRAPHY ||--o{ POPULATION : identifies
    AGE ||--o{ POPULATION : categorises
    YEAR ||--o{ POPULATION : dates
    POPULATION {
        text geo_id PK,FK
        text age_range_id PK,FK
        smallint year PK,FK
        integer population
    }
```

`geography` contains the name, borough code, 2011 census total, and a MultiPolygon in EPSG:27700. `population` contains mid-year estimates only. Its composite key permits one observation per area, age category and year.

1. Verify SHA256 checksums of the bundled source extracts.
2. Reshape the labelled age/year columns into observations. Check that the five disjoint age categories sum to all ages and that working-age equals ages 16–64 in this source.
3. Load boroughs before geographies and dimensions before observations. A transaction makes database construction atomic.
4. Aggregate counts by recorded borough code. Compute percentages from summed counts, not averages of local percentages.
5. Compare a representative interior point of each LSOA with the borough polygons. Require exactly one match and agreement with the recorded code.
6. Compare SQL borough outputs with reference totals calculated separately in Python from the recovered tables.

## Spatial decisions

The archived shapefiles declare British National Grid, EPSG:27700, in their PRJ files. Their metre coordinates are preserved as WKT. `ST_GeomFromText(wkt,27700)` labels those known coordinates; no reprojection is performed in the core example. Validity, non-empty geometry, type and SRID are checked when loading. Spatial GiST indexes are supplied, though this small dataset is not a performance benchmark.

`ST_PointOnSurface` avoids the possibility that a centroid falls outside a concave polygon. `ST_Covers` includes polygon boundaries. A point on a shared boundary may therefore match two boroughs: the query counts matches and reports ambiguity. A synthetic shared-edge test exercises this case.

The check establishes representative-point agreement with the recorded code. It does **not** prove full polygon containment, absence of overlaps/slivers, or official administrative topology. The source boundaries are generalised; the spatial check is restricted to these two boroughs. Stable recorded codes remain the aggregation keys.

A second query checks the whole polygon with `ST_Covers` and measures the portion outside its borough with `ST_Difference` and `ST_Area`. A separate `ST_Union` per recorded borough produces the cartographic outlines in `london.mapped_outline`. [Inspect the differences in both directions](validation.md#how-the-boundaries-differ).

## References

- [PostGIS: ST_PointOnSurface](https://postgis.net/docs/ST_PointOnSurface.html)
- [PostGIS: ST_Covers](https://postgis.net/docs/ST_Covers.html)
- [PostGIS: ST_SetSRID](https://postgis.net/docs/ST_SetSRID.html) and [ST_Transform](https://postgis.net/docs/ST_Transform.html)

## Reading the map

The [QGIS map](../results/population-change.pdf) compares the 2001 and 2013 mid-year estimates on fixed 2011 Lower Layer Super Output Area (LSOA) boundaries. Camden is on the left and Hackney on the right. Orange marks areas where the estimate fell or stayed the same. Deeper blues indicate larger percentage increases.

| Population change | Camden | Hackney | Total areas |
| --- | ---: | ---: | ---: |
| No change or decline | 17 | 18 | 35 |
| Over 0% to 10% | 45 | 28 | 73 |
| Over 10% to 25% | 44 | 45 | 89 |
| Over 25% to 50% | 23 | 29 | 52 |
| Over 50% to 100% | 4 | 15 | 19 |
| Over 100% | 0 | 9 | 9 |
| **All areas** | **133** | **144** | **277** |

All nine areas where the estimated population more than doubled were in Hackney. In Hackney 028E, an increase of 1,321 people translates into 614.42% because the starting population was only 215. The darkest shade groups all increases above 100%, leaving more colours to distinguish the smaller changes.

The counts describe neighbourhoods. To calculate the change in each borough's population, sum its residents in each year before calculating the percentage. [Source credits](data_provenance.md#attribution) · [How the map was checked](validation.md#neighbourhood-export)

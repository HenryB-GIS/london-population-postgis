"""Rebuild the London sample from private coursework. Always use a new directory."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import re

from prepare import AGES, YEARS, FIELDS, normalise


def count(value):
    text = str(value)
    if not text.isascii() or not text.isdigit():
        raise ValueError(f'Expected a non-negative integer, got {value!r}')
    return int(text)


def pivot(records, areas):
    """Select the sample without letting duplicate cells overwrite earlier rows."""
    codes = {area[0] for area in areas}
    if not codes or len(codes) != len(areas):
        raise ValueError('Missing or duplicate neighbourhoods')
    years = {str(year) for year in YEARS}
    ages = {age for age, _, _ in AGES}
    values = {}
    for row in records:
        code, year = row['geo_id'], row['year']
        if code not in codes or year not in years:
            continue
        age = row['age_range_id']
        if age not in ages or None in row:
            raise ValueError(f'Unexpected record for {code} in {year}')
        key = code, age, int(year)
        if key in values:
            raise ValueError(f'Duplicate population key {key}')
        values[key] = count(row['population'])
    columns = [(age, year) for age, _, _ in AGES for year in YEARS]
    if len(values) != len(areas) * len(columns):
        raise ValueError('Incomplete population grid')
    wide = [[area[0], area[1]] + [values[area[0], age, year] for age, year in columns]
            for area in areas]
    # Check the disjoint age totals and the overlapping working-age column.
    normalise((dict(zip(FIELDS, map(str, row))) for row in wide), FIELDS)
    return wide, values


def boundaries(folder):
    # These imports are needed only to rebuild the historical spatial files.
    import shapefile
    from shapely.geometry import shape, MultiPolygon
    from pyproj import CRS

    boroughs, areas = [], []
    for stem in ('london_boroughs', 'london_lsoa'):
        path = folder / f'{stem}.shp'
        if CRS.from_wkt(path.with_suffix('.prj').read_text()).to_epsg() != 27700:
            raise ValueError(f'Unexpected CRS for {stem}')
        with shapefile.Reader(str(path)) as layer:
            for record in layer.iterShapeRecords():
                fields = record.record.as_dict()
                name = fields['name'] if stem == 'london_boroughs' else fields['lad11nm']
                if name not in {'Camden', 'Hackney'}:
                    continue
                geom = shape(record.shape.__geo_interface__)
                if geom.geom_type not in ('Polygon', 'MultiPolygon') or geom.is_empty or not geom.is_valid:
                    raise ValueError(f'Expected a valid polygon in {stem}')
                wkt = MultiPolygon([geom]).wkt if geom.geom_type == 'Polygon' else geom.wkt
                if stem == 'london_boroughs':
                    boroughs.append([fields['gss_code'], name, wkt])
                else:
                    areas.append([fields['lsoa11cd'], fields['lsoa11nm'], fields['lad11cd'],
                                  count(fields['pop_2011']), wkt])
    if len(areas) != 277 or len(boroughs) != 2 or {r[1] for r in boroughs} != {'Camden', 'Hackney'}:
        raise ValueError('Unexpected geography selection')
    if len({r[0] for r in boroughs}) != 2 or {r[2] for r in areas} != {r[0] for r in boroughs}:
        raise ValueError('Inconsistent borough keys')
    return sorted(boroughs), sorted(areas)


def rounded(n, d):
    return str((Decimal(n) * 100 / Decimal(d)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP))


def reference(boroughs, areas, values):
    expected = []
    for code, name, _ in boroughs:
        ids = {r[0] for r in areas if r[2] == code}
        n01 = sum(values[c, 'ar1', 2001] for c in ids)
        n13 = sum(values[c, 'ar1', 2013] for c in ids)
        o01 = sum(values[c, 'ar6', 2001] for c in ids)
        o13 = sum(values[c, 'ar6', 2013] for c in ids)
        census = sum(r[3] for r in areas if r[2] == code)
        expected.append([code, name, len(ids), n01, n13, n13-n01, rounded(n13-n01, n01),
                         rounded(o01, n01), rounded(o13, n13), census])
    return expected


def write(path, fields, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def destination(base, tables, out):
    out = out.resolve()
    if out.exists() or any(out.is_relative_to(p.resolve()) for p in (base, tables)):
        raise ValueError('Use a new output directory outside both source trees')
    return out


def extract(base, tables, out):
    out = destination(base, tables, out)
    boroughs, areas = boundaries(base / 'Assignment 5/SpatialSQL_data/SpatialSQL_data')
    with (tables / 'population.csv').open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ['geo_id', 'age_range_id', 'year', 'population']:
            raise ValueError('Unexpected population columns')
        wide, values = pivot(reader, areas)
    expected = reference(boroughs, areas, values)
    script = tables / 'main.py'
    if not script.is_file():
        raise FileNotFoundError('Missing original reshape script')
    out.mkdir(parents=True, exist_ok=False)
    inputs = out / 'data/input'
    inputs.mkdir(parents=True)
    (out / 'results').mkdir()
    (out / 'archive').mkdir()
    write(inputs / 'boroughs.csv', ['borough_code', 'borough_name', 'wkt_27700'], boroughs)
    write(inputs / 'lsoas.csv', ['geo_id', 'geo_name', 'borough_code', 'census_population_2011',
                                'wkt_27700'], areas)
    write(inputs / 'population_wide.csv', FIELDS, wide)
    write(out / 'results/expected_borough_summary.csv',
          ['borough_code', 'borough_name', 'lsoa_count', 'population_2001', 'population_2013',
           'absolute_change', 'change_percent', 'age65_share_2001', 'age65_share_2013',
           'census_population_2011'], expected)
    # Export only a portable workbook reference, even when rebuilding from the archive.
    safe_script, hits = re.subn(rb"(?m)^file_path = [^\r\n]+",
                                b"file_path = r'PATH/TO/lsoa-data.xls'", script.read_bytes())
    if hits != 1:
        raise ValueError('Expected one workbook path in the archived script')
    (out / 'archive/original_reshape_2024.py').write_bytes(safe_script)
    manifest = {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(inputs.glob('*.csv'))}
    # Preserve the archived Windows manifest byte for byte, including its line endings.
    manifest_text = (json.dumps(manifest, indent=2) + '\n').replace('\n', '\r\n')
    (out / 'data/checksums.json').write_bytes(manifest_text.encode('utf-8'))
    return {'lsoas': len(areas), 'population_rows': len(values), 'expected': expected}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coursework-root', required=True, type=Path)
    parser.add_argument('--original-tables', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(extract(args.coursework_root, args.original_tables, args.output), indent=2))

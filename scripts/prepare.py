"""Validate the bundled historical sample and normalise it (Python standard library).

Portfolio revision, December 2026; AI-assisted. Original pandas script is archived.
Run from any directory: python scripts/prepare.py
"""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
AGES = [('ar1', 'All ages', False), ('ar2', '0-15', True),
        ('ar3', '16-29', True), ('ar4', '30-44', True),
        ('ar5', '45-64', True), ('ar6', '65+', True),
        ('ar7', 'Working age (16-64 in this source)', False)]
YEARS = (2001, 2013)
FIELDS = ['geo_id', 'geo_name'] + [f'{a}_{y}' for a, _, _ in AGES for y in YEARS]

def normalise(rows, fields):
    if fields != FIELDS:
        raise ValueError('Unexpected columns/order: this loader expects the documented sample contract')
    geography, population, seen = [], [], set()
    for row in rows:
        code = row['geo_id']
        if not code or not row['geo_name'] or code in seen:
            raise ValueError(f'Missing or duplicate geography: {code!r}')
        seen.add(code)
        geography.append((code, row['geo_name']))
        vals = {}
        for age, _, _ in AGES:
            for year in YEARS:
                value = row[f'{age}_{year}']
                if value is None or not value.isascii() or not value.isdigit():
                    raise ValueError(f'Population must be a non-negative integer: {code}, {age}, {year}')
                vals[age, year] = int(value)
                population.append((code, age, year, int(value)))
        for year in YEARS:
            if sum(vals[a, year] for a, _, disjoint in AGES if disjoint) != vals['ar1', year]:
                raise ValueError(f'Age categories do not sum to all ages: {code}, {year}')
            if sum(vals[a, year] for a in ('ar3','ar4','ar5')) != vals['ar7', year]:
                raise ValueError(f'Working-age total differs from ages 16-64: {code}, {year}')
    if not geography:
        raise ValueError('No population rows')
    return sorted(geography), sorted(population)

def write(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(fields)
        out.writerows(rows)

def main():
    checksums = json.loads((ROOT/'data/checksums.json').read_text(encoding='utf-8'))
    for path, digest in checksums.items():
        if hashlib.sha256((ROOT/path).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Input checksum mismatch: {path}')
    with (ROOT/'data/input/population_wide.csv').open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        geography, population = normalise(reader, reader.fieldnames)
    with (ROOT/'data/input/lsoas.csv').open(encoding='utf-8', newline='') as f:
        spatial = list(csv.DictReader(f))
    expected_geo = sorted((r['geo_id'],r['geo_name']) for r in spatial)
    if geography != expected_geo or len({r['geo_id'] for r in spatial}) != len(spatial):
        raise ValueError('Population and spatial geography keys/names differ')
    out = ROOT/'data/generated'
    out.mkdir(exist_ok=True)
    write(out/'geography.csv', ['geo_id','geo_name'], geography)
    write(out/'population.csv', ['geo_id','age_range_id','year','population'], population)
    write(out/'age.csv', ['age_range_id','age_range','is_partition'],
          [(a,n,str(d).lower()) for a,n,d in AGES])
    write(out/'year.csv', ['year'], [(y,) for y in YEARS])
    print(f'Validated {len(geography)} geographies and wrote {len(population)} population rows.')

if __name__ == '__main__':
    main()

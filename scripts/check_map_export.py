"""Check every exported QGIS join value independently against the wide input."""
import csv
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def index(rows, field='geo_id'):
    result = {}
    for row in rows:
        key = row[field]
        if not key or key in result:
            raise ValueError(f'Missing or duplicate {field}: {key!r}')
        result[key] = row
    return result


def percent(start, end):
    if start == 0:
        return ''
    value = Decimal(100 * (end - start)) / start
    return str(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def verify(areas, populations, boroughs, results):
    if not (areas.keys() == populations.keys() == results.keys()):
        raise ValueError('Map, input and export IDs differ')
    shares = []
    for key, geo in areas.items():
        row, actual = populations[key], results[key]
        start, end = int(row['ar1_2001']), int(row['ar1_2013'])
        expected = dict(geo_id=key, geo_name=geo['geo_name'],
                        borough_name=boroughs[geo['borough_code']]['borough_name'],
                        population_2001=str(start), population_2013=str(end),
                        absolute_change=str(end - start), change_percent=percent(start, end))
        if row['geo_name'] != geo['geo_name'] or actual != expected:
            raise ValueError(f'Export differs from inputs at {key}')
        if actual['change_percent']:
            shares.append(Decimal(actual['change_percent']))
    return shares


def main():
    def read(name, key='geo_id'):
        with (ROOT / name).open(encoding='utf-8-sig', newline='') as f:
            return index(csv.DictReader(f), key)
    shares = verify(read('data/input/lsoas.csv'), read('data/input/population_wide.csv'),
                    read('data/input/boroughs.csv', 'borough_code'), read('results/lsoa_change.csv'))
    if len(shares) != 277:
        raise ValueError('Expected 277 areas with defined change')
    # Upper bounds inclusive. Keep zero in the first class.
    classes = Counter(sum(p > limit for limit in (0, 10, 25, 50, 100)) for p in shares)
    print(f'{len(shares)} map rows verified. Range {min(shares)}% to {max(shares)}%.')
    print(f'Unchanged areas: {shares.count(0)}. Suggested class counts: {[classes[i] for i in range(6)]}')


if __name__ == '__main__':
    main()

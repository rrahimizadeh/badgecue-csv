"""Annotate CSV contact rows without dropping source records. No network access."""
import argparse
import csv
import sys
from collections import Counter
from io import StringIO


def review(source, destination, column='email'):
    """Copy CSV rows from source to destination, adding a review_status column.

    Returns a Counter with first, duplicate and missing totals. Raises
    ValueError or csv.Error on malformed input.
    """
    rows = csv.reader(source, strict=True)
    header = next(rows, [])
    keys = [s.strip().casefold() for s in header]
    wanted = column.strip().casefold()
    if wanted not in keys or len(set(keys)) != len(keys) or 'review_status' in keys:
        raise ValueError(f'Use unique headers including {column} and omit review_status')
    index = keys.index(wanted)
    out = csv.writer(destination)
    out.writerow(header + ['review_status'])
    seen = {}
    counts = Counter(first=0, duplicate=0, missing=0)
    for number, row in enumerate(rows, 2):
        if len(row) != len(header):
            raise ValueError(f'Wrong field count at record {number}')
        email = row[index].strip().casefold()
        if not email:
            kind, status = 'missing', 'missing'
        elif email in seen:
            kind, status = 'duplicate', f'possible duplicate of record {seen[email]}'
        else:
            seen[email] = number
            kind, status = 'first', 'first occurrence'
        counts[kind] += 1
        out.writerow(row + [status])
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='UTF-8 CSV file to read')
    parser.add_argument('destination', help='new CSV file to create; never overwritten')
    parser.add_argument('--column', default='email', metavar='HEADER',
                        help='header of the address column (default: email)')
    args = parser.parse_args(argv)
    # Buffer the result so malformed input never leaves a partial file behind.
    output = StringIO()
    try:
        with open(args.source, encoding='utf-8-sig', newline='') as source:
            counts = review(source, output, args.column)
        with open(args.destination, 'x', encoding='utf-8', newline='') as target:
            target.write(output.getvalue())
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"{sum(counts.values())} rows: {counts['first']} first occurrences, "
          f"{counts['duplicate']} possible duplicates, {counts['missing']} missing")
    return 0


if __name__ == '__main__':
    sys.exit(main())

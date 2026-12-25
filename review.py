"""Annotate CSV contact rows without dropping source records."""
import csv
import sys


def review(source, destination):
    rows = csv.reader(source, strict=True)
    header = next(rows, [])
    keys = [s.strip().casefold() for s in header]
    if 'email' not in keys or len(set(keys)) != len(keys) or 'review_status' in keys:
        raise ValueError('Use unique headers including email and omit review_status')
    index = keys.index('email')
    out = csv.writer(destination)
    out.writerow(header + ['review_status'])
    seen = {}
    for number, row in enumerate(rows, 2):
        if len(row) != len(header):
            raise ValueError(f'Wrong field count at record {number}')
        email = row[index].strip().casefold()
        if not email:
            status = 'missing'
        elif email in seen:
            status = f'possible duplicate of record {seen[email]}'
        else:
            seen[email] = number
            status = 'first occurrence'
        out.writerow(row + [status])


if __name__ == '__main__':
    from io import StringIO
    output = StringIO()
    with open(sys.argv[1], encoding='utf-8-sig', newline='') as source:
        review(source, output)
    with open(sys.argv[2], 'x', encoding='utf8', newline='') as target:
        target.write(output.getvalue())

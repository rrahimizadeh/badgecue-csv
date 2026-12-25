# BadgeCue CSV

Find repeated email addresses in a contact list before you import it. The tool
runs locally, never drops or merges a row, and makes no network requests.
Python 3.10+ with no dependencies.

## Quick start

    git clone https://github.com/rrahimizadeh/badgecue-csv
    cd badgecue-csv
    python review.py example.csv reviewed.csv

It prints `3 rows: 1 first occurrences, 1 possible duplicates, 1 missing` and
writes `reviewed.csv`:

| Name | Email | review_status |
| --- | --- | --- |
| Alex | alex@example.org | first occurrence |
| ALEX | Alex@example.org | possible duplicate of record 2 |
| Dana | | missing |

Record numbers count the header as 1, so they match spreadsheet row numbers
when no field contains a line break.

To install it as a command, run `python -m pip install .` in a virtual
environment, then use `badgecue-csv example.csv reviewed.csv`.

## Options and exit codes

If your address column is not called email, name it:

    python review.py contacts.csv reviewed.csv --column "E-mail Address"

Header matching ignores case and surrounding spaces. Exit 0 means the file was
written, whether or not duplicates were found. Exit 2 means bad usage or input:
the reason goes to stderr and no output file is created. An existing output
file is never overwritten.

## Use from Python

    from review import review

    with open('contacts.csv', encoding='utf-8-sig', newline='') as source, \
            open('reviewed.csv', 'x', encoding='utf-8', newline='') as target:
        counts = review(source, target)
    print(counts['duplicate'])

Unlike the command, `review` writes as it reads, so an error can leave a
partial file.

## Limits

- Input must be UTF-8 and comma-separated, with unique headers and the same
  number of fields in every row.
- Comparison ignores case and surrounding spaces only. It does not treat
  `a.b@` and `ab@`, or `a+tag@` and `a@`, as the same address.
- A shared mailbox can belong to several people. Review flagged rows yourself.
- Source fields are preserved, including possible spreadsheet formulas. Import
  untrusted fields as text.
- The command holds the output in memory.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Never post real contact data.

License: Apache-2.0

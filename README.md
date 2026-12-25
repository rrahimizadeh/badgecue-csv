# BadgeCue CSV

Find repeated email addresses locally before importing a contact list. Python 3.10+ with no external dependencies.

    python review.py example.csv reviewed.csv
    python -m unittest

Use UTF-8 comma-separated files with a unique email header. The output must be a new file. Each row gets a review_status pointing to the first matching record (header counts as 1). Comparison ignores surrounding whitespace and case. Missing addresses remain separate. Shared mailboxes may represent different people. Review flagged rows manually.

Source fields are preserved, including possible spreadsheet formulas. Import untrusted fields as text. Output is buffered in memory. Keep contact files private and use synthetic fixtures for contributions.
License — Apache-2.0

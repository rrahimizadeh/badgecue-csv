import csv
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from review import main


class CommandLine(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name, 'in.csv')
        self.target = Path(folder.name, 'out.csv')

    def run_cli(self, *extra):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = main([str(self.source), str(self.target), *extra])
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def test_summary_and_rows(self):
        self.source.write_text('Name,Email\nAlex,a@b.org\nAL,A@b.org\nDana,\n', encoding='utf-8')
        code, out, _ = self.run_cli()
        self.assertEqual(code, 0)
        self.assertEqual(out, '3 rows: 1 first occurrences, 1 possible duplicates, 1 missing\n')
        with self.target.open(encoding='utf-8', newline='') as result:
            self.assertEqual([row[-1] for row in csv.reader(result)], [
                'review_status', 'first occurrence', 'possible duplicate of record 2', 'missing'])

    def test_column_option_and_bom(self):
        self.source.write_text('E-mail Address,Name\nx@y.org,Zoë\n', encoding='utf-8-sig')
        self.assertEqual(self.run_cli('--column', 'e-mail address')[0], 0)
        self.assertIn('Zoë', self.target.read_text(encoding='utf-8'))

    def test_existing_output_is_untouched(self):
        self.source.write_text('email\na@b.org\n', encoding='utf-8')
        self.target.write_text('keep me', encoding='utf-8')
        self.assertEqual(self.run_cli()[0], 2)
        self.assertEqual(self.target.read_text(encoding='utf-8'), 'keep me')

    def test_bad_input_creates_no_output(self):
        for raw in (b'name\nx\n', b'email,name\na@b.org\n', b'email\n"open\n', b'email\n\xff\n', b''):
            with self.subTest(raw=raw):
                self.source.write_bytes(raw)
                code, _, err = self.run_cli()
                self.assertEqual(code, 2)
                self.assertIn('error:', err)
                self.assertFalse(self.target.exists())

    def test_missing_source(self):
        self.assertEqual(self.run_cli()[0], 2)


if __name__ == '__main__':
    unittest.main()

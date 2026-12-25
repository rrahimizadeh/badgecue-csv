import unittest
from io import StringIO
from review import review, csv


class Review(unittest.TestCase):
    def test_records(self):
        target = StringIO()
        review(StringIO('name,Email\n"Lee, Jo", A@b.org\nJo,a@B.org\nX,\nY,\n'), target)
        target.seek(0)
        rows = list(csv.reader(target))
        self.assertEqual(rows[1][:2], ['Lee, Jo', ' A@b.org'])
        self.assertEqual(rows[2][-1], 'possible duplicate of record 2')
        self.assertEqual([r[-1] for r in rows[3:]], ['missing', 'missing'])

    def test_invalid(self):
        for raw in ['name', 'email,Email', 'email\na,b', 'email,review_status']:
            with self.assertRaises(ValueError):
                review(StringIO(raw), StringIO())

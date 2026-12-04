import unittest
from search import search

DOC = "Leave policy: employees get 20 leaves.\r\n\r\nOffice opens at 9 am."

class SearchTest(unittest.TestCase):
    def test_match(self):
        self.assertIn("Office", search(DOC, "When does the office open?")[0])
    def test_no_match(self):
        self.assertEqual(search(DOC, "salary"), [])
    def test_empty(self):
        self.assertEqual(search("", "leave"), [])
        self.assertEqual(search(DOC, ""), [])
    def test_only_stopwords(self):
        self.assertEqual(search(DOC, "what is the"), [])
    def test_limit(self):
        self.assertEqual(len(search("cat\n\n" * 9, "cat")), 3)

if __name__ == "__main__":
    unittest.main()

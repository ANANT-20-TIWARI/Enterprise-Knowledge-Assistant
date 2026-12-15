import importlib.util
import unittest

from loaders import to_text
from search import chunks, highlight, rank, search, stem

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

    def test_stemming(self):
        self.assertEqual({stem("leave"), stem("leaves"), stem("leaving")}, {"leav"})
        self.assertIn("Leave", search(DOC, "how many leave")[0])

    def test_rare_word_ranks_higher(self):
        text = "cat cat cat cat\n\ncat zebra"
        self.assertTrue(search(text, "cat zebra")[0].endswith("zebra"))

    def test_multi_document_source(self):
        results = rank({"a.txt": "apples are red", "b.txt": "bananas are yellow"}, "banana")
        self.assertEqual([r.source for r in results], ["b.txt"])

    def test_long_paragraph_is_split(self):
        long = "This is a sentence. " * 100
        self.assertGreater(len(chunks(long)), 1)

    def test_highlight_escapes_html(self):
        out = highlight("<b>leave</b> now", "leave")
        self.assertIn("&lt;b&gt;<mark>leave</mark>", out)
        self.assertNotIn("<b>", out)


class LoaderTest(unittest.TestCase):
    def test_txt_and_bom(self):
        self.assertEqual(to_text("a.txt", b"\xef\xbb\xbfhi"), "hi")

    def test_bad_encoding(self):
        with self.assertRaises(ValueError):
            to_text("a.txt", b"\xff\xfe\x00")

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            to_text("a.exe", b"x")

    @unittest.skipUnless(importlib.util.find_spec("reportlab"), "reportlab not installed")
    def test_pdf_paragraphs(self):
        from io import BytesIO
        from reportlab.platypus import Paragraph, SimpleDocTemplate
        from reportlab.lib.styles import getSampleStyleSheet
        buf = BytesIO()
        style = getSampleStyleSheet()["Normal"]
        SimpleDocTemplate(buf).build([Paragraph("Cats purr.", style), Paragraph("Dogs bark.", style)])
        results = rank({"a.pdf": to_text("a.pdf", buf.getvalue())}, "dogs")
        self.assertEqual(results[0].text, "Dogs bark.")

    def test_docx(self):
        from io import BytesIO
        from docx import Document
        doc, buf = Document(), BytesIO()
        doc.add_paragraph("Hello world")
        doc.save(buf)
        self.assertIn("Hello world", to_text("a.docx", buf.getvalue()))

    def test_corrupt_pdf(self):
        with self.assertRaises(ValueError):
            to_text("a.pdf", b"not a pdf")


if __name__ == "__main__":
    unittest.main()

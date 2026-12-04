
from labeler.report.reformat import split_text_code

import unittest

class TestReformat(unittest.TestCase):
 
    def test_split_text_code(self):
        text = """Here is some text
                ```
                print("Hello")
                ```
                """
        q, code = split_text_code(text)
        self.assertEqual(code.strip(), 'print("Hello")', f"Code was not extracted correctly. Got: {code}")
        self.assertIn("Here is some text", q, f"Question text was not extracted correctly. Got: {q}")

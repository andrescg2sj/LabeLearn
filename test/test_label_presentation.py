

import unittest
import json

from labeler.presentation.content import ContentFormatter


class TestPresentation(unittest.TestCase):

    def setUp(self):
        self.formatter = ContentFormatter()


    def test_format_html_opt_content(self):

        path = "res/test/db1/exercises/optimized/test-question1.json"

        with open(path, "rt") as file_in:
            content = json.load(file_in)
        
        html = self.formatter.format_html_opt_content(content)



    def test_format_html_exercise(self):

        path = "res/test/db1/exercises/slide10/exercise10.json"

        with open(path, "rt") as file_in:
            content = json.load(file_in)

        
        html = self.formatter.format_html_exercise(content)
        #raise RuntimeError("Whatever")
        #format_html_opt_content("test", content)


import os
import unittest

from cltools.querycli import different_fields, different_or_single
from labeler.report.exporthtml import filter_rows




class TestExport(unittest.TestCase):


    def test_filter_rows(self):
        rows = [["field","a","b"],
                ["distance", 1,2],
                ["weight", 2,2]]
        
        
        filtered_rows = filter_rows(rows, different_fields)
        self.assertEqual(len(filtered_rows),2)

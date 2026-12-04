import unittest

from config import Database
from labeler.report.queryext import ExtendedQuerier

#TODO: Configurable DB



class TestQueryExt(unittest.TestCase):

    def setUp(self):
        self.test_db = Database("res/test/db1")


    def test_get_stacked_table(self):
        username = ""
        exercises = [""]


    def test_get_labels(self):
        username = "test-user1"
        formname = "round1"

        requested = ["20250327-164053/result-doc-egmod1-6.json", "20250327-112416/result-doc-egmod1-9.json"]
        DBQUERIER = ExtendedQuerier(self.test_db)
        labels = DBQUERIER.get_labels_with_form(formname, username)
        self.assertGreater(len(labels), 0, "Expected non empty data")
        self.assertEqual(type(labels), dict, "Expected a dictionary")
        found =  set(requested).intersection(labels.keys())


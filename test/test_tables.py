import unittest

from labeler.report.tables import Table



class TestExerciseList(unittest.TestCase):

    def test_from_csv(self):
        table = Table.from_csv("res/test/test_table.csv")
        self.assertIsInstance(table, Table, "Should return a Table instance")
        self.assertGreater(table.count_rows(), 0, "Table should have rows")


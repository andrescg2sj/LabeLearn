import os
import unittest

from cltools.querycli import different_fields, different_or_single




class TestQueryCLI(unittest.TestCase):

    def test_different_fields(self):

        self.assertTrue(different_fields(None, [1,2]))
        self.assertFalse(different_fields(None, [2,2]))
        self.assertTrue(different_fields(None, [2]))

    def test_different_or_single(self):

        self.assertTrue(different_or_single(None, [1,2]))
        self.assertFalse(different_or_single(None, [2,2]))
        self.assertFalse(different_or_single(None, [2]))



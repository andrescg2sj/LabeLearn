
import json
from labeler._version import __version__
import os
import unittest


PACKAGE_FILE = "package.json"

class TestConfig(unittest.TestCase):

    def test_version(self):
        with open(PACKAGE_FILE) as input:
            pkg =  json.load(input)
        
        self.assertEqual(__version__, pkg["version"], "Version mismatch.")

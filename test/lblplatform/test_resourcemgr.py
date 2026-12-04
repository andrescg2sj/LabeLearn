


import os
import tempfile
import unittest

from config import Database
from labeler.exercises.contentformat import get_exercise_pipeline_by_path
from labeler.platform.resourcemgr import ResourceManager



class TestResourceMgr(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(dir="data/test")
        self.database = Database(self.temp_dir.name)
        os.makedirs(os.path.join(self.temp_dir.name, "exercises"))
        os.makedirs(os.path.join(self.temp_dir.name, "execreg"))

        self.rm = ResourceManager(self.database) 

    def tearDown(self):
        self.temp_dir.cleanup()


    def test_get_result_pipeline(self):
        filename_pipelines = [("res/test/pipelines/test-pipeline1.json", "01234567"),
                              ("res/test/pipelines/result-egmod1-5.json", "egmod1"),
                              ("res/test/pipelines/test-pipeline2.json", "optimizer1")
                              ]
        for filename, pline in filename_pipelines:
            retrieved_pline = get_exercise_pipeline_by_path(filename)
            self.assertEqual(pline, retrieved_pline, "Extracted pipeline from" + filename)


    def test_get_regexec_pipeline(self):
        filename_pipelines = [
                              ("res/test/regexec/execreg-egmod1-5.csv", "egmod1"),
                              ("res/test/regexec/test-pipeline1.csv", "optimizer1")
                              ]
        for filename, pline in filename_pipelines:
            retrieved_pline = self.rm.get_regexec_pipeline(filename)
            self.assertEqual(pline, retrieved_pline, "Extracted pipeline from " + filename)


    def test_get_pipeline(self):

        #filename, category, default="_noname"):
        data = [
            ("res/test/regexec/execreg-egmod1-5.csv", "execution", "egmod1"),
            ("res/test/regexec/execreg-chain01-1.csv", "execution", "chain01"),
            ("res/test/pipelines/test-pipeline1.json", "result", "01234567")
        ]
        for filename, category, pline in data:
            retrieved_pline = self.rm.get_pipeline(filename, category)
            self.assertEqual(pline, retrieved_pline, "pipeline retrieved from %s file: %s" % (category, filename))
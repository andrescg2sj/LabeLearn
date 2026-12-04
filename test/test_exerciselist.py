import unittest

from labeler.registry.registry import Registry
from labeler.report.old_elist import exercises_by_pipeline, list_exercises_pipeline, organize_by_pipeline



class TestExerciseList(unittest.TestCase):

    #def test_exercises_by_pipeline(self):
    #    exercises = exercises_by_pipeline()
    #    self.assertGreater(len(exercises), 0, "Exercises organized by pipeline")

    def test_organize_by_pipeline(self):
        exc_plines = [("exc1", "pipelineA"),
                      ("exc2", "pipelineA"),
                      ("exc3", "pipelineB"),
                      ("exc4", "pipelineC"),]
        organized = organize_by_pipeline(exc_plines)

        self.assertEqual(set(organized["pipelineA"]),set(["exc1","exc2"]), "Wrong content for pipelineA")
        self.assertEqual(organized["pipelineB"],["exc3"], "Wrong content for pipelineB")
        self.assertEqual(organized["pipelineC"],["exc4"], "Wrong content for pipelineC")
        pass

    def test_list_exercises_pipeline(self):
        NUM_EXERCISES = 7
        registry = Registry("res/test/db1/exercises")
        exc_plines = list_exercises_pipeline(ex_registry=registry)
        self.assertEqual(len(exc_plines), NUM_EXERCISES, "Unexpected number of entries.")
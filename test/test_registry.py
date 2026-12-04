
import unittest

from labeler.registry.registry import Registry

class TestRegistry(unittest.TestCase):

    def test_walk(self):
        DB1_EXERCISES = 7
        path = "res/test/db1/exercises"
        reg = Registry(path)
        #for root, files, folders in os.walk(path):
        #    print(root)
        
        files = list(reg.walk())
        #files = set()
        #for file in reg.walk():
        #    #print(file)
            #ex_id = parse_id(file)
        #    files.add(path)
        self.assertEqual(len(files), DB1_EXERCISES)
        #print("number: ", len(files))

    def test_load_exercise(self):
        registry = Registry("res/test/db1/exercises")
        path = "slide10/exercise10.json"
        exercise = registry.load_exercise(path)
        self.assertIn("question", exercise)
        self.assertIn("type", exercise)
        self.assertIn("options", exercise)
        #print(exercise)


    def test_relative_path(self):
        full_path = "res/test/db1/exercises/slide10/exercise10.json"
        registry = Registry("res/test/db1/exercises")
        rel_path = registry.relative_path(full_path)
        self.assertEqual("slide10/exercise10.json", rel_path, "Relative path.")

    def test_expand_wildcards(self):
        pattern = "egmod-dif12/*"
        registry = Registry("res/test")
        items = registry.expand_pattern(pattern)
        self.assertEqual(20, len(items))
        for item in items:
            self.assertTrue(item.startswith("egmod-dif12"))

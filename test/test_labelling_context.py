import unittest

from labeler.platform.labels import ContextFactory, LabelingContext
from labeler.registry.registry import Registry

LABELS_PATH = "data/unittest/labels"

class TestUsers(unittest.TestCase):

    def __init__(self, args):
        super().__init__(args)
        self.label_registry = Registry(LABELS_PATH)
        self.context_factory = ContextFactory(self.label_registry)


    def test_add_task(self):

        #context = LabelingContext([])
        context = self.context_factory.create("testuser", [])
        context.add_task("234")

        self.assertEqual(1, len(context.tasks), "Wrong number of tasks")




    def test_set_labels(self):

        #context = LabelingContext([])
        context = self.context_factory.create("testuser", [])
        context.add_task("path/to/exercise")

        task =context.get_task()

        labels ={"path": task["path"],"comments":"Ok"}
        context.set_labels(labels)

        self.assertEqual(1, len(context.done), "Wrong number of done tasks.")

        

    def test_advance(self):
        #context = LabelingContext([])
        context = self.context_factory.create("testuser", [])
        print("init tasks:", len(context.tasks))
        if len(context.tasks) > 0:
            print(context.tasks[0])
        paths = ["path/to/exercise1","path/to/exercise2","path/to/exercise3"]
        for p in paths:
            context.add_task(p)

        print("test tasks:", len(context.tasks))
        for p in paths[:2]:
            context.set_labels({"path": p, "comments": "Ok"})
            result = context.advance()
            self.assertTrue(result, "Failed to advance.")

        context.set_labels({"path": paths[2], "comments": "Ok"})
        result = context.advance()
        self.assertFalse(result, "Should not advance in the third step.")


    def test_save(self):
        context = self.context_factory.create("testuser", [])
        path = self.label_registry.absolute_path("context.json")
        context.save(path)


    def test_factory_load(self):
        context = self.context_factory.create("testuser", [])
        path = self.label_registry.absolute_path("f-context.json")
        context.add_task("path/to/exercise")
        context.save(path)

 
        context2 = self.context_factory.load("testuser", path)

        self.assertEqual(context.backup, context2.backup, "backup")
        self.assertEqual(len(context.tasks), len(context2.tasks), "tasks")
        self.assertTrue(hasattr(context2, "registry"), "Context registry")


    def test_add_labels(self):
        labels_registry = Registry(LABELS_PATH)
        #exercises_registry = Registry("data/exercises")
        cfactory = ContextFactory(labels_registry)
        new_context = cfactory.create("testuser")


        new_context.add_task("path/to/exercise")

        labels = {"errors":False, "metadata": {}}
        new_context.add_labels(labels)

        self.assertEqual(len(new_context.done), 1, "Number of done tasks.")

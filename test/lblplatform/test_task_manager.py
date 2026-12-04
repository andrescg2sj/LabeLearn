
import os
import shutil
import tempfile
import unittest

from config import Database, join_path
from labeler.platform.taskmanager import TaskManager
from labeler.platform.uploadmanager import UploadManager




class TestTaskManager(unittest.TestCase):

    
    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory(dir="data/test")
        self.database = Database(self.temp_dir.name)
        os.makedirs(os.path.join(self.temp_dir.name, "exercises"))
        os.makedirs(os.path.join(self.temp_dir.name, "execreg"))
        os.makedirs(os.path.join(self.temp_dir.name, "users"))
        with open(os.path.join(self.temp_dir.name, "labelusers.json"), "wt") as file_out:
            file_out.write("{}")
            

        self.pack_folder = os.path.join(self.temp_dir.name, "exercises", "pack01")
        os.makedirs(self.pack_folder)

        exercise1 = "res/test/egmod-dif12/result-egmod-dif12-0.json"
        exercise2 = "res/test/egmod-dif12/result-egmod-dif12-1.json"


        self.tm = TaskManager(self.database)

        self.example_exercise1 = self.tm.resource_mgr.copy_and_register(exercise1, "result", "pack01")
        self.example_exercise2 = self.tm.resource_mgr.copy_and_register(exercise2, "result", "pack01")
        self.tm.create_user("testuser", "test1")
        self.tm.store_users()
        
    
    def tearDown(self):
        self.temp_dir.cleanup()

    def test_resource_manager(self):
        self.assertIsNotNone(self.tm.resource_mgr)

    def test_create_user(self):

        self.tm.create_user("user2", "secret2")
        user = self.tm.get_user("user2")
        self.assertIsNotNone(user)


    def test_add_task(self):


        task_number = self.tm.get_task_num("testuser")
        self.tm.op_addtask("testuser", self.example_exercise1)
        self.assertEqual(self.tm.get_task_num("testuser"), task_number+1)


    def test_clear_tasks(self):

        self.tm.op_addtask("testuser", self.example_exercise2)
        self.assertGreater(self.tm.get_task_num("testuser"),0)
        self.tm.op_cleartasks("testuser")
        self.assertEqual(self.tm.get_task_num("testuser"),0)



    def test_remove_pending_tasks_basic(self):
        # add two tasks
        before = self.tm.get_task_num("testuser")
        self.tm.op_addtask("testuser", self.example_exercise1)
        self.tm.op_addtask("testuser", self.example_exercise2)
        self.assertEqual(self.tm.get_task_num("testuser"), before + 2)

        # remove the first pending task
        res = self.tm.op_remove_pending_tasks("testuser", index=0, count=1)
        self.assertEqual(res, TaskManager.TASK_RESULT_OK)
        # one task should remain
        self.assertEqual(self.tm.get_task_num("testuser"), before + 1)

    def test_remove_pending_tasks_overflow_count(self):
        # add two tasks
        self.tm.op_cleartasks("testuser")
        self.tm.op_addtask("testuser", self.example_exercise1)
        self.tm.op_addtask("testuser", self.example_exercise2)
        self.assertEqual(self.tm.get_task_num("testuser"), 2)

        # request to remove more tasks than available from index 1
        res = self.tm.op_remove_pending_tasks("testuser", index=1, count=10)
        self.assertEqual(res, TaskManager.TASK_RESULT_OK)
        # only the tail tasks should be removed, leaving one task at index 0
        self.assertEqual(self.tm.get_task_num("testuser"), 1)

    def test_remove_pending_tasks_invalid_parameters_when_no_tasks_to_remove(self):
        # ensure single task present
        self.tm.op_cleartasks("testuser")
        self.tm.op_addtask("testuser", self.example_exercise1)
        self.assertEqual(self.tm.get_task_num("testuser"), 1)

        # try to remove starting at index equal to length -> count becomes 0 -> invalid parameters
        res = self.tm.op_remove_pending_tasks("testuser", index=1, count=1)
        self.assertEqual(res, TaskManager.TASK_RESULT_INVALID_PARAMETERS)
        # tasks unchanged
        self.assertEqual(self.tm.get_task_num("testuser"), 1)

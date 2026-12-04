




import os
import unittest

from config import Database
from labeler.platform.labelserver import LabelServer
from labeler.platform.taskmanager import TaskManager
from labeler.registry.fileutils import unique_filename



class TestLabelServer(unittest.TestCase):


    def setUp(self):
        config = {}
        self.test_db = Database("res/test/db1")

        ts = TaskManager(database=self.test_db)

        self.test_server = LabelServer(task_manager=ts, config=config)

    def test_unique_filename(self):
        path = "res/test/filenames"

        basename = "12345-ag"
        ext = ".json"
        filename = unique_filename(path, basename, ext)
        self.assertEqual("12345-ag.json", filename, "Filename not created correctly")
        self.assertEqual(basename+ext, filename, "filename")
        tgt_path = os.path.join(path, filename)
        self.assertFalse(os.path.exists(tgt_path), "test file already exists.")
        with open(tgt_path, "wt") as file_out:
            file_out.write("\n")

        filename2 = unique_filename(path, basename, ext)
        self.assertEqual("12345-ag1.json", filename2, "duplicated filename")
        os.remove(tgt_path)

    def test_show_report(self):
        dbq = self.test_server.get_db_querier()
        user = self.test_server.taskMgr.get_user("test-user1")
        context = dbq.ctxQrr.get_context(user)

        html = self.test_server.show_report(user, page=0, select_task=["2","3"])



    def test_autoupload(self):

        #setup server

        pass
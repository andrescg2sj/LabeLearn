




import os
import tempfile
import unittest

import cherrypy

from client.client import secure_upload_file
from config import Database
from labeler.platform.labelserver import LabelServer
from labeler.platform.taskmanager import TaskManager
from labeler.registry.fileutils import unique_filename



class TestLabelServerHttp(unittest.TestCase):


    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory(dir="data/test")
        self.database = Database(self.temp_dir.name)
        os.makedirs(os.path.join(self.temp_dir.name, "exercises"))
        os.makedirs(os.path.join(self.temp_dir.name, "execreg"))

        config = {}

        ts = TaskManager(self.database)
        ts.create_user("mytestuser", "secret123")
        cherrypy.tree.mount(LabelServer(task_manager=ts,config=config), '/', {'/': {'tools.sessions.on': True}})
        cherrypy.engine.start()

    def tearDown(self):
        cherrypy.engine.stop()
        



    def test_autoupload(self):
        # setup client

        #e(filename, category,user,password, domain="localhost", port=80,service="autoupload",assign: str = None, form : str = None):
        text = secure_upload_file("res/test/20251121-chain1.tar.gz", "targz", "mytestuser","secret123",assign="andres", form="ramesh2024_at")
        prefix = "Tasks assigned: "
        self.assertIsNotNone(text, "No response received.")
        self.assertEqual(text[:len(prefix)], prefix, "Unexpected result")


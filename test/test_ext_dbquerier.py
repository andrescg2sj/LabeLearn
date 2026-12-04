

import os
import unittest

from config import Database
from labeler.platform.labelserver import LabelServer
from labeler.platform.taskmanager import TaskManager
from labeler.registry.fileutils import unique_filename
from labeler.report.queryext import ExtendedQuerier



class TestExtendedDBQuerier(unittest.TestCase):

    def setUp(self):
        self.test_db = Database("res/test/db1")



    def test_get_labels_with_form(self):

        config = {}
        ts = TaskManager(self.test_db)

        server = LabelServer(task_manager=ts, config=config)

        formname = "round1"
        username = "test-user1"

        dbquerier = server.get_db_querier()
        extdb = ExtendedQuerier.from_dbquerier(dbquerier)

        labels = extdb.get_exercises_reviewed_with_form(formname, username)
        self.assertNotEqual(0, len(labels), "Number of labels was not expected to be zero.")

        


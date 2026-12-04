
import unittest

from config import Database
from labeler.platform.usermanager import UserManager


class TestUserMgr(unittest.TestCase):

    def setUp(self):
        self.test_db = Database("res/test/db1")
        self.um = UserManager(database=self.test_db)

    def test_load_users(self):
        self.assertIn("test-email", self.um.users_list())


    
    def test_find_by_email(self):

        user = self.um.get_user_by_email("test.email@example.com")
        self.assertIsNotNone(user, "Returned no user.")
        self.assertEqual(user.username, "test-email", "Users do not match.")
                
    pass

import filecmp
import io
import os
import tempfile
import unittest

from labeler.resources.digest import ExperimentSetDigest
from config import Database
from labeler.platform.uploadmanager import UploadManager
#from labeler.registry.registry import Registry  # adjust import to match your project structure

class Part:

    def __init__(self, filename, file):
        self.filename = filename
        self.file = file

class TestUploadManager(unittest.TestCase):


    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory(dir="data/test")
        self.database = Database(self.temp_dir.name)
        os.makedirs(os.path.join(self.temp_dir.name, "exercises"))
        os.makedirs(os.path.join(self.temp_dir.name, "execreg"))

        self.um = UploadManager(self.database)


    def tearDown(self):
        self.temp_dir.cleanup()


    def test_upload_file(self):
        

        self.um = UploadManager(self.database)


        # Create an in-memory binary buffer
        buffer = io.BytesIO()

        # Write binary data
        buffer.write(b"Hello, world!")

        # Seek back to the start before reading
        buffer.seek(0)
        simulated_file = Part("mytext.txt", buffer)
        print(self.temp_dir.name)

        path = self.um.store_file(simulated_file, self.temp_dir.name)
        self.assertTrue(os.path.exists(os.path.join(self.temp_dir.name,"mytext.txt")))



     


    def test_auto_store_result(self):


        username = "testuser"

        buffer = io.BytesIO()
        category = "result"
        original = "res/test/db1/exercises/result-egmod-dif31-0.json"
        with open(original, "rb") as file_in:
            buffer.write(file_in.read())
        buffer.seek(0)

        uploaded_file= Part("mytext.txt", buffer)
        resources = self.um.auto_store_file(uploaded_file, category, username)
        self.assertIsInstance(resources, dict, "Unexpected return type")
        rel_path = resources[category][0]
        self.assertTrue(filecmp.cmp(original, self.um.ex_registry.absolute_path(rel_path)), "Files don't match")
        # --------- tar

    def test_auto_store_targz(self):
        username = "testuser"

        buffer = io.BytesIO()
        original = "res/test/20251121-chain1.tar.gz"
        category = "targz"
        with open(original, "rb") as file_in:
            buffer.write(file_in.read())
        buffer.seek(0)

        uploaded_file= Part("chain1.tar.gz", buffer)
        resources = self.um.auto_store_file(uploaded_file, category, username)
        self.assertIsInstance(resources, dict, "Unexpected return type")
        
        self.assertGreater(len(resources["result"]), 0, "Failed to unpack bundled files. ")


    def test_store_file(self):

        username = "testuser"

        buffer = io.BytesIO()
        original = "res/test/20251121-chain1.tar.gz"
        category = "targz"
        with open(original, "rb") as file_in:
            buffer.write(file_in.read())
        buffer.seek(0)

        tgt_filename = "chain1.tar.gz"
        uploaded_file= Part("20251121-chain1.tar.gz", buffer)
        dst_folder = self.temp_dir.name
        size = self.um.store_file(uploaded_file, dst_folder, tgt_filename)
        self.assertGreater(size, 0, "No bytes stored.")
        self.assertTrue(os.path.exists(os.path.join(dst_folder, tgt_filename)), "Failed to store file.")


    def test_get_target_folder(self):
        #src_path, username, package_name
        pass



    def test_relocate_category(self):

        username = "testuser"
        #digest_filename = "res/test/20251121-113411/digest.json"

        
        original = "res/test/20251121-chain1.tar.gz"

        self.um.unpack(original, "targz", self.temp_dir.name)

        digest_filename = self.um.find_digest(self.temp_dir.name)
        self.assertTrue(os.path.exists(digest_filename), "Digest not found")
        location, _ = os.path.split(digest_filename)
        digest = ExperimentSetDigest.load(digest_filename)
        self.assertIsNotNone(digest_filename)
        self.assertGreater(len(digest.get_results()), 0, "No results in digest")
        results = self.um.relocate_category("result", digest.get_results(), username, digest.package_name, location)
        self.assertIsNotNone(results, "Failed to relocate results")
        self.assertEqual(len(results), len(digest.get_results()), "Not all results were successfully relocated.")
        
        for rel_path in results:
            self.assertTrue(self.um.ex_registry.exists(rel_path), "Missing result:"+ rel_path)
        pass

        ex_regs = self.um.relocate_category("execution", digest.get_exec_regs(), username, digest.package_name, location)
        self.assertIsNotNone(ex_regs, "Failed to relocat exection registers.")
        self.assertEqual(len(ex_regs), len(digest.get_exec_regs()), "Not all execution registers were successfully relocated.")
        
        for filename in ex_regs:
            self.assertTrue(self.um.ex_registry.exists(rel_path), "Missing execution_register:"+ rel_path)
        pass


    def test_relocate_digest(self):

        self.um.unpack("res/test/20251121-chain1.tar.gz", "targz", self.temp_dir.name)
        digest_filename = self.um.find_digest(self.temp_dir.name)
        self.assertIsNotNone(digest_filename)

        resources = self.um.relocate_digest_contents(digest_filename, "testuser")
        self.assertIsNotNone(resources, "Failed to relocate resources.")
        self.assertGreater(len(resources["result"]), 0, "No results.")
        self.assertGreater(len(resources["execution"]), 0, "No execution registers.")




    def test_store_temp_file(self):
    

        buffer = io.BytesIO()
        original = "res/test/db1/exercises/result-egmod-dif31-0.json"
        with open(original, "rb") as file_in:
            buffer.write(file_in.read())
        buffer.seek(0)

        filename = "20251121-chain1.tar.gz"
        uploaded_file= Part(filename, buffer)
        dst_folder = self.temp_dir.name
        dst_path = self.um.store_temp_file(uploaded_file, dst_folder)
        #def store_temp_file(self, uploaded_file , username):
        #self.assertEqual(dst_path, dst_folder, "Stored in a different path.")
        self.assertTrue(os.path.exists(dst_path), "Failed to store file")
        
    def test_unpack(self):


        original = "res/test/20251121-chain1.tar.gz"
        self.assertTrue(os.path.exists(original), "Test file not found.")
        dst_folder = self.temp_dir.name
        digest_path = UploadManager.unpack(original, category="targz", destination=dst_folder)

        self.assertTrue(os.path.exists(os.path.join(self.temp_dir.name, "20251121-113411")), "Uncompressed folder not found.")
        self.assertIsNotNone(digest_path)

    def test_find_digest(self):

        start_path = "res"
        path = self.um.find_digest(start_path)
        self.assertIsNotNone(path)

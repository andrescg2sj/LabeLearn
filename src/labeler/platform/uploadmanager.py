import csv

import os
import subprocess

from labeler.resources.digest import ExperimentSetDigest
from config import Database
from labeler.platform.resourcemgr import ResourceManager
from labeler.utils.utils import gen_timestamp
import logging
import shutil


CHUNK_SIZE = 8192

#TODO (Design): should this be a sub-class of Registry?

class UploadManager(ResourceManager):


    def __init__(self, database : Database):
        super().__init__(database)
        self.database.UPLOAD_FOLDER = self.database.from_root("uploads")
        



    def store_file(self, uploaded_file, destination_folder= None,new_filename=None):
        """

        Parameters:
            - uploaded_file: MIME Part object provided by CherryPy 
        """
        if destination_folder is None:
            destination_folder = self.database.UPLOAD_FOLDER
        size = 0
        if new_filename is None:
            new_filename = uploaded_file.filename
        dst_path = os.path.join(destination_folder, new_filename)

        with open(dst_path,"wb") as file_out:
            while True:
                data = uploaded_file.file.read(CHUNK_SIZE)
                if not data:
                    break
                file_out.write(data)
                size += len(data)
        
        return size




    def relocate_file(self,tmp_path, username, category, package_name = None):
        """
        Returns:
            relative path to registered resource (or None if it could not be relocated)
        """

        rel_folder = ResourceManager.get_target_relative_folder_for_file(tmp_path, username, category, package_name)


        if rel_folder is None:
            logging.warning(f"Unknown category: {category}. Could not relocate file {tmp_path}")
            return None

        self.create_folders(category, rel_folder)
        rel_path = self.copy_and_register(tmp_path,category, rel_folder)
        os.remove(tmp_path) #remove temporary file

        return rel_path
        
    
    def relocate_category(self, category, items: list, username, package_name, src_location):
        """
        Returns:
             - list of relative paths
        """
        resources = []
        if len(items) > 0:
            src_path = os.path.join(src_location, items[0])
            logging.debug(f"src_path: " + src_path)
            #dst_folder = self.get_target_folder(src_path, username, category, package_name)
            rel_folder = ResourceManager.get_target_relative_folder_for_file(src_path, username, category, package_name)
            logging.debug(f"relative folder ({category}): " + rel_folder)

            if rel_folder is None:
                raise ValueError("Could not determine target folder")


            self.create_folders(category, rel_folder)
            for item in items:
                tmp_path = os.path.join(src_location, item)
                logging.debug(f"tmp_path: " + tmp_path)
                rel_path = self.copy_and_register(tmp_path,category, rel_folder)
                os.remove(tmp_path)
                resources.append(rel_path)
        return resources
    

        
    def relocate_digest_contents(self, digest_filename, username):

        digest = ExperimentSetDigest.load(digest_filename)
        location, _ = os.path.split(digest_filename)
        results = self.relocate_category("result", digest.get_results(), username, digest.package_name, location)

        exregs = self.relocate_category("execution", digest.get_exec_regs(), username, digest.package_name, location)

        return {"result": results, "execution": exregs}



    def get_temp_folder(self, username):
        #FIXME: This should be a method of LabelServer, and use self.database
        return os.path.join(self.database.USERS_FOLDER, username, "tmp")

    @staticmethod
    def clean_folder(folder):
        if not os.path.isdir(folder):
            return
        for filename in os.listdir(folder):
            subpath = os.path.join(folder, filename)
            if os.path.isdir(subpath) and len(os.listdir(subpath)) == 0:
                os.rmdir(subpath)

    def store_temp_file(self, uploaded_file , username) -> str:
        """
        Stores an uploaded file in a temporary location.
        
        See:
        - cherrypy._cpreqbody.Part
        - https://docs.cherrypy.dev/en/latest/pkg/cherrypy._cpreqbody.html#cherrypy._cpreqbody.Part 

        Args:
            - uploadad_file (See: Part)
        """
        filename = uploaded_file.filename

        #temporal upload
        #TODO: use tempfile.TemporalDirectory()
        tstamp = gen_timestamp()
        user_tmp = self.get_temp_folder(username)
        upload_folder = os.path.join(user_tmp, tstamp)

        if not os.path.exists(upload_folder):
            #os.mkdir(upload_folder)
            os.makedirs(upload_folder, exist_ok=True)

        #_, ext = os.path.splitext(filename)
        #if not ext.startswith("."):
        #    ext = "." + ext

        #FIXME: If it is an execution register, it may not have .json extension.
        #tmp_filename = "upload-"+gen_timestamp(fraction=True) + ext
        #filename = unique_filename(upload_folder, "upload-"+gen_timestamp(fraction=True),".json" )

        logging.info("auto_store. filename="+filename +", path="+upload_folder)
        self.store_file(uploaded_file, destination_folder=upload_folder, new_filename = filename)


        #TODO: It's not beautiful to have to rebuild this path
        tmp_path = os.path.join(upload_folder, filename)
        return tmp_path    
    
    @staticmethod
    def find_digest(folder):

        target = "digest.json"
        for root, folders, filenames in os.walk(folder):
            if target in filenames:
                return os.path.join(root, target)
        return None

    @staticmethod
    def unpack(filename, category, destination = None):
        compress = "z" if category == "targz" else "" 
        options = f"-x{compress}vf"

        if destination is None:
            destination, fname = os.path.split(filename)

        result = subprocess.run(["tar",options,filename, '-C', destination])
        if result.returncode < 0:
            raise ValueError("Error code:", result.returncode)

        digest = UploadManager.find_digest(destination)
        return digest



    def auto_store_file(self, uploaded_file, category, username):
        """
        category: 
            'execution': execution register
            'result': pipeline output
            'tar': bundled resources

        Returns:
            - dictionary of results and resuource

        """

        if not category in ("result", "execution", "tar", "targz"):
            raise ValueError("Wrong category: "+ category)

        #size = 0
        tmp_path = self.store_temp_file(uploaded_file, username)
        logging.debug("Temporary uploaded  file:" + tmp_path)

        if category in ("tar", "targz"):
            digest_path = UploadManager.unpack(tmp_path, category)
            if digest_path is None:
                # Could not find digest
                raise FileExistsError("digest.json was not found in package")
            logging.debug("digest file:" + digest_path)

            #relocate all files

            resources  = self.relocate_digest_contents(digest_filename=digest_path, username=username)
            #FIXME: We need to define what to return in this case
            logging.debug(f'resorces - results: {len(resources["result"])}')
            logging.debug(f'resorces - execution: {len(resources["execution"])}')

            return resources
        else:
            rel_path = self.relocate_file(tmp_path, username, category)

            resources = {"result": [], "execution": []}
            resources[category].append(rel_path)

        user_tmp = self.get_temp_folder(username)
        UploadManager.clean_folder(user_tmp)
        
        return resources



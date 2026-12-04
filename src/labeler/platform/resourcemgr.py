

import csv
import logging
import os
from config import Database
from labeler.exercises.contentformat import get_exercise_pipeline_by_path
from labeler.registry.registry import Registry
from labeler.utils.text.advanced import sanitize

class ResourceManager:

    def __init__(self, database : Database, ex_registry : Registry = None):
        self.database = database
        self.ex_registry =  ex_registry
        #TODO: Set in a different method after creation?
        if self.ex_registry is None:
            self.ex_registry = Registry(self.database.EXERCISES_PATH)
        self.exreg_registry = Registry(self.database.EXEC_REG_PATH)


    @staticmethod
    def get_regexec_pipeline(execreg_filename, default="_noname"):
        with open(execreg_filename, "rt") as file_in:
            csvreader = csv.reader(file_in)
            row = next(csvreader)
            _, scope, key, value = tuple(row)
            if key == "pipeline":
                return value
            return scope
        return "_noname"

    @staticmethod
    def get_pipeline(filename, category, default="_noname"):
        if category == "result":
            return get_exercise_pipeline_by_path(filename,default)
        if category == "execution":
            return ResourceManager.get_regexec_pipeline(filename,default)
        return default


    @staticmethod
    def compose_target_relative_folder(username, pipeline_name, package_name = None):
        if package_name is None:
            return os.path.join(username, pipeline_name)
        return os.path.join(username, package_name, pipeline_name)


    @staticmethod
    def get_target_relative_folder_for_file(tmp_path, username, category, package_name = None):
        logging.debug("get pipeline for: " + tmp_path)
        pipeline_name = sanitize(ResourceManager.get_pipeline(tmp_path, category)) 
        logging.debug("pipeline: " + pipeline_name)

        return ResourceManager.compose_target_relative_folder(username, pipeline_name, package_name)


    def create_folders(self, category, rel_path) -> bool:
        if category == "result":
            self.ex_registry.create_folders(rel_path)
            return True
        elif category == "execution":
            self.exreg_registry.create_folders(rel_path)
            return True

        raise False

    def copy_and_register(self, src_path, category, relative_folder):
        """

        Args:
            - src_path: absolute path to a file
            - category of resource
            - relative_folder (within the corresponding category Registry) to move resource into

        Returns:
            - resulting relative path
        """
        if category == "result":
            rel_path = self.ex_registry.copy_and_register(src_path, relative_folder)
            return rel_path
        elif category == "execution":
            rel_path = self.exreg_registry.copy_and_register(src_path, relative_folder)
            return rel_path

        return None
    
    def get_target_folder(self, tmp_path, username, category, package_name = None):

        rel_folder = ResourceManager.get_target_relative_folder_for_file(tmp_path, username, category, package_name)
        
        if category == "result":
            dst_path = os.path.join(self.database.EXERCISES_PATH, rel_folder)
            return dst_path
        elif category == "execution":
            dst_path = os.path.join(self.database.EXEC_REG_PATH, rel_folder)
            return dst_path

        raise ValueError("Unknown category")

    
from config import MAIN_DATABASE, join_path
from labeler.exercises.organize import slides_filenames
from labeler.forms.formserver import FormServer
from labeler.platform.exercisebrowser import FileIndex
from labeler.platform.resourcemgr import ResourceManager
#from labeler.platform.uploadmanager import get_target_folder
from labeler.platform.usermanager import UserManager
from labeler.questions.questionio import load_questions_from_csv
from labeler.registry.registry import Registry
from labeler.registry.webregistry import WebRegistry


import csv
import json
import logging
import os
import shutil

from labeler.platform.labels import _get_labels_prx_from_ctx


class TaskManager(UserManager):


    def __init__(self, database=MAIN_DATABASE, ex_registry : Registry = None, resource_mgr : ResourceManager = None):
        super().__init__(database=database)

        self.registry = ex_registry
        self.resource_mgr = resource_mgr
        if ex_registry is None:
            self.registry = Registry(self.database.EXERCISES_PATH)

        if self.resource_mgr is None:
            self.resource_mgr = ResourceManager(self.database, self.registry)
    
        #self.review = FormServer(self.registry)




    def get_prx_labels(self, exc_rel_path):
        """
        exec_rel_path: relative path to file containing exercise.

        returns: dict of users and labels.
        """

        #labels = []
        labels_dict = {}

        for username in self.users_list():
            user = self.get_context_ready_user(username)
            labels = user.context.get_labels_prx(exc_rel_path)
            #labels = self.find_all_prx_labels_for_user_and_exercise(username, exc_rel_path)
            if exc_rel_path in labels:
                labels_dict[username] = labels
        return labels_dict



    TASK_RESULT_OK = 0
    TASK_RESULT_INVALID_USER = -1
    TASK_RESULT_INVALID_RESOURCE = -2
    TASK_RESULT_INVALID_PARAMETERS = -3

    def get_context_ready_user(self, username):
        user = self.get_user(username)
        if not self.context_ready(user):
            self.load_user_info(user)
        return user



    def op_addtask(self, username, rel_path, form="", prioritize=False):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)
            if self.registry.exists(rel_path) and not self.registry.isdir(rel_path):
                content = self.registry.load_resource(rel_path)
                res_type = content["type"]

                user.context.add_task(rel_path,res_type,form, prioritize)
                self.save_user_info(user)
                return self.TASK_RESULT_OK
            return self.TASK_RESULT_INVALID_RESOURCE
        return self.TASK_RESULT_INVALID_USER

    def op_remove_pending_tasks(self, username, index, count=1):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)
            if index+count > len(user.context.tasks):
                count = len(user.context.tasks) - index

            if count <= 0:
                return self.TASK_RESULT_INVALID_PARAMETERS
            
            user.context.tasks = user.context.tasks[:index]+ user.context.tasks[index+count:]

            self.save_user_info(user)
            return self.TASK_RESULT_OK
        return self.TASK_RESULT_INVALID_USER




    def op_move_exercise(self, rel_path : str, target_rel_path : str):
        """
        Moves a exercise within the registry, and updates the label references.

        Returns:
            - True if succeeded, False if failed.
        """

        #move resource
        result_rel_path = self.registry.move(rel_path, target_rel_path)

        if result_rel_path is None:
            return False



        #update labels
        #TODO: Create ProxyLabel or ProxyLabelManager for these operations
        #TODO: Raise exception if data ends partially updated, or inconsistency is found.
        prx_labels = self.get_prx_labels(rel_path)

        for username in prx_labels.keys():
            for item in prx_labels[username]:
                if "labels-path" in item:
                    # modify file "labels-path"
                    user = self.get_context_ready_user(username)
                    labels = user.context.load_labels(item["labels-path"])
                    if "metadata" in labels and "src-path" in labels["metadata"]:
                        if labels["src-path"] != rel_path:
                            logging.warning(f'Found inconsistent data:' +
                                            f' Username {username} points to {item["labels-path"]} as the '+ 
                                            f'container of labels for exercise {rel_path}.' + 
                                            f'But labels in this file refer to {labels["src-path"]}')
                            labels["src-path"] = result_rel_path
                            user.context.save_labels(item["labels-path"], labels)

                    
                if "content" in item:
                    # Any need to modify the content?
                    pass

        return True


        


    def op_remove_done_task(self, username, index):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)
            try:
                del user.context.done[index]
                self.save_user_info(user)
                return self.TASK_RESULT_OK
            except:
                return self.TASK_RESULT_INVALID_RESOURCE
        return self.TASK_RESULT_INVALID_USER


    def op_move_tasks_to_front(self, username, count):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)
            try:
                user.context.tasks = user.context.tasks[-count:] + user.context.tasks[:-count]
                self.save_user_info(user)
                return self.TASK_RESULT_OK
            except Exception as e:
                print("error:", str(e))
                return self.TASK_RESULT_INVALID_RESOURCE
        return self.TASK_RESULT_INVALID_USER


    def op_cleartasks(self, username):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)
            logging.info("num tasks before clearing: %d" %len(user.context.tasks))
            user.context.tasks = []
            logging.info("num tasks after clearing: %d" %len(user.context.tasks))
            self.save_user_info(user)
            return self.TASK_RESULT_OK
        return self.TASK_RESULT_INVALID_USER

    def op_add_resource(self, src_path, username, category="result", package_name =None):
        """
        Returns: relative path to the resource
        """
        #full_path = auto_store_file(src_path, username)
        #return full_path
        rel_folder = ResourceManager.get_target_relative_folder_for_file(src_path, username, category, package_name)
        self.resource_mgr.create_folders(category, rel_folder)
        rel_path = self.resource_mgr.copy_and_register(src_path,category, rel_folder)

        return rel_path


    def get_task_num(self, username):
        if self.user_exists(username):
            user = self.get_context_ready_user(username)

            return len(user.context.tasks)
        raise ValueError("Invalid user:"+username)


    @staticmethod
    def task_list(tasks, separator=","):
        """
        task: list of {"type": task_type, "id": content_id}
        """
        return separator.join([t["id"] for t in tasks])
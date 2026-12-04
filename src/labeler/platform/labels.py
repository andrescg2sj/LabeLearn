

#TODO: Remove references to labels["id"]?

import csv
from datetime import datetime
from labeler.registry.fileutils import change_extension
from labeler.platform.taskpaginator import TaskPaginator
import logging

import json

import os

from labeler.registry.registry import Registry
from labeler.utils.text.basic import escape
from labeler.utils.utils import gen_timestamp

#TODO: deprecated
# - remove 'id'
LABEL_HEADERS = ["id","errors", "difficulty", "tags", "comments"]


def save_labels(labels):
    timestamp = gen_timestamp()
    filename = f"labels-selection-{timestamp}.json"
    with open(filename,"wt") as file_out:
        json.dump(labels, file_out)


def load_labels_from_file(abs_path):
    with open(abs_path, "rt") as file_in:
        data = json.load(file_in)
    return data

DEFAULT_SETTINGS = {"review-panel-side": "left"}

class LabelingContext:



    def __init__(self, registry : Registry, tasks=[], backup_filename=None,data=None):
        if data:
            self.__dict__ = data

            #Transition
            if not "settings" in data:
                self.settings = DEFAULT_SETTINGS.copy()
        else:
            logging.debug("Creating user context")
            self.tasks = tasks
            self.backup = backup_filename
            self.current = 0
            self.done = []
            self.settings = DEFAULT_SETTINGS.copy()
        #TODO: backup path should be relative to data folder (not to the server execution base folder)
        #self.write_backup_headers()
        self.registry = registry
        #logging.debug("tasks: %d" % len(self.tasks))


    ##################
    ## Settings     ##
    ##################

    def get_settings(self, item):
        return self.settings.get(item, None)
    
    def change_side(self, side):
        if side in ("left","right"):
            self.settings["review-panel-side"] = side
        

    ##################
    ## Others     ##
    ##################


    def serializable_copy(self):
        lc = LabelingContext(None, self.tasks, self.backup)
        lc.done = self.done.copy()
        return lc



    def write_backup_headers(self):
        with open(self.backup,"at") as file_out:
            csvwriter = csv.writer(file_out)
            csvwriter.writerow(LABEL_HEADERS)

    def load(self, filename):
        logging.debug("Loading user context (from %s)"%filename)
        with open(filename, "rt") as file_in:
            self.__dict__ = json.load(file_in)

    def save(self, filename):
        with open(filename, "wt") as file_out:
            #json.dump(self.__dict__, file_out)
            copy = self.serializable_copy()
            copy_dict = copy.__dict__
            del copy_dict["registry"]
            #FIXME: estamos guardando todas las labels por duplicado
            json.dump(copy_dict, file_out)

    #TODO: maybe Task should be a class on its own
    def is_done(self, task: dict):
        return "labels-path" in task
        

    def get_labels(self, task):
        if "labels-path" in task:
            labels = self.load_labels(task["labels-path"])
            return labels
        elif "content" in task:
            #Old data
            return task["content"]
        return None


    def get_labels_by_index(self, task_index):
        task = self.done[task_index]
        return self.get_labels(task)

    def count_done(self):
        return len(self.done)

    def load_labels(self, content_path):
        abs_path = self.registry.absolute_path(content_path)
        #TODO:
        # consider alternative: Registry.load_resource()
        return load_labels_from_file(abs_path)


    def save_labels(self, content_path, labels):
        abs_path = self.registry.absolute_path(content_path)
        with open(abs_path, "wt") as file_out:
            json.dump(labels, file_out)
        


    def go_back(self):
        if -self.current >= len(self.done):
            return False
        self.current -= 1
        return True
    


    def advance(self):
        #FIXME: I think something in
        # the  transition mechanism needs to be redesigned.
        # i.e. this method needs to be rethinked together with add_labels.
        if self.current < 0:
            self.current += 1
        if self.current == len(self.tasks):
            return False
        return True

    def jump(self, index):
        if index <= 0 and index >= -len(self.done):
            self.current = index
        

    #FIXME: deprecated
    def get_id_labels(self):
        if self.current < 0:
            task = self.done[self.current]
            exerciseid = task["id"]
            return task["id"], task["content"]
        elif self.current < len(self.tasks):
            exerciseid = self.tasks[self.current]["id"]
            labels = None
            return exerciseid, labels
        raise IndexError(self.current)

    def task_is_available(self):
        if len(self.tasks) == 0 and self.current >= 0:
            return False
        if self.current < 0 and -self.current > len(self.done):
            return False
        return True
        
    def get_task_index(self):
        return len(self.done)+ self.current


    def get_task(self):
        if self.current < 0:
            return self.done[self.current]
        elif self.current < len(self.tasks):
            return self.tasks[self.current]
        raise IndexError(self.current)

    def new_task(self, path,task_type="exercise",form="", first=False):
        if form != "":
            return {"type":task_type, "path": path, "form": form}
        else:
            return {"type":task_type, "path": path}

    def add_task(self, path,task_type="exercise",form="", first=False):
        new_task = self.new_task(path,task_type,form)
        if first:
            self.tasks.insert(0, new_task)
        else:
            self.tasks.append(new_task)


    #FIXME: "id" interface is deprecated
    def _old_add_task(self, exerciseid,task_type="exercise",first=False):
        new_task = {"type":task_type, "id": exerciseid}
        if first:
            self.tasks = [new_task]+ self.tasks
        else:
            self.tasks.append(new_task)
    
    def backup_labels(self, task_type, labels):
        if task_type == "exercise":
            self.backup_labels_csv(labels)
        else:
            #TODO: backup other labels
            pass

    #def get_current_labels(self):

    def generate_labels_path(self, content_path):
        _, filename = os.path.split(content_path)
        basename, _ = os.path.splitext(filename)
        
        return self.registry.unique_filename(".", basename + "-labels", ".json")



    def update_current_labels(self, labels):
        done_task = self.done[self.current]
        #labels["metadata"]["src-path"] = done_task["path"]

        if "form" in done_task:
            labels["metadata"]["form"] = done_task["form"]

        #done_task["content"] = labels
        self.__update_task_labels(done_task, labels)

    def __update_task_labels(self, done_task, labels):
        assert done_task in self.done
        self.save_labels(done_task["labels-path"],labels)
        self.backup_labels(done_task["type"],labels)


    def search_task(self, exc_rel_path):
        for i, task in enumerate(self.done):
            if task["path"] == exc_rel_path:
                return i
        return -1


    def update_labels_task(self, exc_rel_path, labels):
        task_index = self.search_task(exc_rel_path)
        if task_index >= 0:
            task = self.done[task_index]
            if not "metadata" in labels:
                labels["metadata"] = {"src-path": exc_rel_path, "form": task["form"]}
            logging.debug("updating task:"+ task["path"])
            self.__update_task_labels(task, labels)
        else:
            #create a new task
            
            form = labels["metadata"]["form"] if "form" in labels["metadata"] else ""
            task = self.new_task(exc_rel_path, form=form)
            logging.debug("creating done task:"+ task["path"])
            self.__add_done_task(task, labels)
            


    def __add_done_task(self, task, labels):
        labels_path = self.generate_labels_path(task["path"])
        task["labels-path"] = labels_path
        #abs_path = self.registry.absolute_path(labels_path) 
        self.save_labels(labels_path, labels)
        
        self.done.append(task)
        self.backup_labels(task["type"],labels)


    def add_labels(self, labels):
        task = self.tasks.pop(self.current)
        labels["metadata"]["src-path"] = task["path"]

        if "form" in task:
            labels["metadata"]["form"] = task["form"]

        #task["content"] = labels
        self.__add_done_task(task, labels)

    #TODO: Is the interface intuitive? Invoking get_task() does not remove the task. 
    #
    def set_labels(self, labels):
        if not "metadata" in labels:
            labels["metadata"] = {}
        labels["metadata"]["updated"] = datetime.now().isoformat()

        if self.current < 0:
            if  -self.current <= len(self.done):
                self.update_current_labels(labels)
                return True
            return False
        if self.current < len(self.tasks):
            self.add_labels(labels)
            return True
        return False 
        #raise IndexError("cannot insert labels")

    def get_done_paginator(self):
        return TaskPaginator(self.done)

    def backup_labels_csv(self, labels):
        if self.backup:
            #labels_row = [escape(str(labels[key])) for key in LABEL_HEADERS]
            label_headers = list(labels.keys())
            labels_row = [escape(str(labels[key])) for key in label_headers]
            with open(self.backup,"at") as file_out:
                csvwriter = csv.writer(file_out)
                csvwriter.writerow(labels_row)


    #TODO: is at which level of abstration should we maange label_prxs?
    #TODO: Is this interface reasonable? should it return just a dict()?
    def get_labels_prx(self, exc_rel_path : str):
        """
        returns: [{"labels-path": <labels-path> }]
        """

        labels = []
        for done_task in self.done:
            if "path" in done_task and done_task["path"] == exc_rel_path:
                if "labels-path" in done_task:
                    labels.append({"labels-path": done_task["labels-path"]})
                elif "content" in done_task:
                    labels.append({"content": done_task["content"]})

        return labels


class ContextFactory:

    def __init__(self, registry: Registry):
        self.registry = registry
    
    def create(self, username:str, tasks=[], backup_filename=None,data=None) -> LabelingContext:
        sub_registry = self.registry.sub_registry(username)
        return LabelingContext(sub_registry, tasks, backup_filename, data)
    
    def load(self, username, filename) -> LabelingContext:
        #FIXME: this overlaps with LabelingContext.load()
        # But LabelingContext.load() is not being used.
        logging.debug("load Context from:"+ filename)
        sub_registry = self.registry.sub_registry(username)
        with open(filename, "rt") as file_in:
            data = json.load(file_in)
        return LabelingContext(sub_registry, data=data)


#DEPRECATED
def _get_labels_prx_from_ctx(exc_rel_path : str, context : LabelingContext):
    """
    returns: [{"labels-path": <labels-path> }]
    """

    labels = []
    for done_task in context.done:
        if "path" in done_task and done_task["path"] == exc_rel_path:
            if "labels-path" in done_task:
                labels.append({"labels-path": done_task["labels-path"]})
            elif "content" in done_task:
                labels.append({"content": done_task["content"]})

    return labels
  

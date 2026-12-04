
"""
labels file from version 0.1.1
"""

#TODO: Remove references to labels["id"]?

import csv
from config import MAIN_DATABASE
from labeler.registry.fileutils import change_extension


import json

import os

from labeler.utils.text.basic import escape
from labeler.utils.utils import gen_timestamp

def get_labels_filename(filename):
    prefix = "extypes"
    if filename.startswith(prefix):
        filename = filename[len(prefix):]
    filename = "labels"+ change_extension(filename,"json")
    return os.path.join(MAIN_DATABASE.LABELS_PATH, filename)


def save_labels(labels):
    timestamp = gen_timestamp()
    filename = f"labels-selection-{timestamp}.json"
    with open(filename,"wt") as file_out:
        json.dump(labels, file_out)


LABEL_HEADERS = ["id","errors", "difficulty", "tags", "comments"]

class LabelingContext:



    def __init__(self, tasks=[], backup_filename=None,data=None):
        if data:
            self.__dict__ = data
            return
        self.tasks = tasks
        self.current = 0
        self.done = []
        #TODO: backup path should be relative to data folder (not to the server execution base folder)
        self.backup = backup_filename
        #self.write_backup_headers()

    def write_backup_headers(self):
        with open(self.backup,"at") as file_out:
            csvwriter = csv.writer(file_out)
            csvwriter.writerow(LABEL_HEADERS)

    def load(self, filename):
        with open(filename, "rt") as file_in:
            self.__dict__ = json.load(file_in)

    def save(self, filename):
        with open(filename, "wt") as file_out:
            json.dump(self.__dict__, file_out)

    def go_back(self):
        if -self.current >= len(self.done):
            return False
        self.current -= 1
        return True
    


    def advance(self):
        if self.current < 0:
            self.current += 1
            if self.current == 0 and len(self.tasks) == 0:
                return False
            return True
        elif len(self.tasks) > 0:
            #FIXME: already done in set labels. I need to rethink
            # the whole transition mechanism.
            #self.tasks.pop(0)
            return True
        return False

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

    def get_task(self):
        if self.current < 0:
            return self.done[self.current]
        elif self.current < len(self.tasks):
            return self.tasks[self.current]
        raise IndexError(self.current)


    def add_task(self, exerciseid,task_type="exercise",first=False):
        new_task = {"type":task_type, "id": exerciseid}
        if first:
            self.tasks = [new_task]+ self.tasks
        else:
            self.tasks.append(new_task)
    

    #TODO: Is the interface intuitive? Invoking get_task() does not remove the task. 
    #
    def set_labels(self, labels):
        done_count = len(self.done)
        if self.current < 0:
            if  -self.current <= done_count:
                done_task = self.done[self.current]
                done_task["content"] = labels
                if done_task["type"] == "exercise":
                    self.backup_labels_csv(labels)
                else:
                    #TODO: backup other labels
                    pass
                return True
            return False
        if self.current < len(self.tasks):
            task = self.tasks.pop(self.current)
            task["content"] = labels
            self.done.append(task)
            if task["type"] == "review_exercise":
                self.backup_labels_csv(labels)
            else:
                #TODO
                pass
            return True
        return False 
        #raise IndexError("cannot insert labels")

    def backup_labels_csv(self, labels):
        if self.backup:
            labels_row = [escape(str(labels[key])) for key in LABEL_HEADERS]
            with open(self.backup,"at") as file_out:
                csvwriter = csv.writer(file_out)
                csvwriter.writerow(labels_row)

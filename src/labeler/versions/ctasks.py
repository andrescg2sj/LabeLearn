



import argparse
import json
import shutil
from labeler.exercises.old import search_exercise
from labeler.platform.labels import LabelingContext
from config import MAIN_DATABASE
from labeler.registry.registry import Registry

def convert_tasks(filename):
    """
    convert from version 0.1.1 (tasks as id-number) to version 0.3.1.
    strctures. 
    """


def backup_file(filename):
    backup = filename +".old"
    
    shutil.copy(filename,backup)


def update_format_tasks(old_tasks, new_context : LabelingContext,  form = None):
    """
    old_tasks: list of task-id (numbers)
    """
    for ot in old_tasks:
        #TODO
        task_path = search_exercise(ot)
        #new_task = {"type":"exercise","path":task_path}
        if form:
            new_context.add_task(task_path, "exercise", form)
        else:
            new_context.add_task(task_path, "exercise")






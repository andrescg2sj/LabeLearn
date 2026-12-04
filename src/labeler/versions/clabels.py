

"""
## Convert Labels

This program reads an old version (0.1.1) user info and translates it to a newer version (0.3)

- 0.1.1. All tasks and labels are stored in the user data file.

- 0.3.1. File annotations. Annotations are stored in different files (e.g. labels/ folder)

old version:

- load full user data (Load LabelingContext, old version)
- for each task:
    - extract data.
    - save to a new file. LabelingContext.save_labels()
"""

import json
from labeler.platform.labels import ContextFactory
from labeler.registry.registry import Registry
import labeler.versions.v0_1_1.labels
import labeler.exercises.old
from config import MAIN_DATABASE


def load_user_info_v0_1_1(filename):
    with open(filename, "rt") as file_in:
        data = json.load(file_in)
    return labeler.versions.v0_1_1.labels.LabelingContext(data=data)

def old_to_new_labels(registry, old_labels):
    new_labels = dict()
    for key in old_labels.keys():
        if key == "id":
            #path:
            try:
                ex_id = old_labels["id"]
                if ex_id == None:
                    raise ValueError("id is None")
                rel_path = labeler.exercises.old.search_exercise(ex_id, registry)
                if rel_path == None:
                    raise ValueError(f"rel_path for id {ex_id} is None.")

                new_labels["path"] = str(rel_path)
            except ValueError as e:
                print(str(e))
                new_labels["path"] = None

        else:
            new_labels[key] = old_labels[key]
    return new_labels 


def update_done_tasks(old_context, new_context):
    exercises_registry = Registry(MAIN_DATABASE.EXERCISES_PATH)

    count_none = 0 
    for done in old_context.done:
        #print(done.keys())
        #print([done[key] for key in ["id","errors","difficulty"]])
        new_labels = old_to_new_labels(exercises_registry, done)
        if "path" in done:
            exc_path = done["path"]
        elif "id" in done:
            exc_path = labeler.exercises.old.search_exercise(done["id"])

        new_context.add_task(path=exc_path)

        if new_labels["path"] == None:
            count_none += 1
        else:
            labels_path = new_context.generate_labels_path(new_labels["path"]) 
            print("Writing:", labels_path)
            new_context.set_labels(new_labels)
            print("done tasks:", len(new_context.done))
            #new_context.save_labels(labels_path,new_labels)
    return count_none



def transform_labels(username, src_user_filename, new_user_filename, labels_reg_path):

    labels_registry = Registry(labels_reg_path)
    cfactory = ContextFactory(labels_registry)
    new_context = cfactory.create(username)

    #load old user
    old_context = load_user_info_v0_1_1(src_user_filename)

    count_none = update_done_tasks(old_context, new_context)
    
    ## Save context
    print("Writing context (ver 0.3):", new_user_filename)
    new_context.save(new_user_filename)

    print("num tasks:", len(old_context.tasks))
    print("none path:", count_none)    


def example_transform_labels():
    user_data_path = "data/examples/legacy/exgen/server/user1.json"
    user_new_path = "data/examples/legacy/exgen/postproc/user1.json"
    labels_path = "data/examples/legacy/exgen/postproc/labels/"
    username = "user1"
    transform_labels(username, user_data_path, user_new_path, labels_path)



if __name__ == "__main__":

    #transform_labels("testuser", "data/testuser.json", "data/test/testuser2.json", "data/test/labels")
    example_transform_labels()

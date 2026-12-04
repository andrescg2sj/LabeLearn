
import os
import json
import sys

def count_metadata(folder):
    metadata = 0
    for filename in os.listdir(folder):
        full_path = os.path.join(folder, filename)
        with open(full_path, "rt") as file_in:
            data = json.load(file_in)
            if "metadata" in data:
                metadata += 1
    return metadata

def add_metadata(filename, new_metadata):
    with open(filename, "rt") as file_in:
        data = json.load(file_in)
    
    if not "metadata" in data:
        data["metadata"] = {}

    metadata = data["metadata"]
    for key in new_metadata:
        metadata[key] = new_metadata[key]

    with open(filename, "wt") as file_out:
        json.dump(data, file_out)
        
def add_form(folder, formname):
    for filename in os.listdir(folder):
        full_path = os.path.join(folder, filename)
        add_metadata(full_path, {"form": formname})



if __name__ == "__main__":

    path = sys.argv[1]
    formname = sys.argv[2]
    add_form(path, formname)
    metadata = count_metadata(path)
    print("files with metadata:", metadata)        
        

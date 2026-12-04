
import json
import shutil

from labeler.platform.labels import LabelingContext


def update_user_data(filename):
    backup = filename +".old"
    
    shutil.copy(filename,backup)

    with open(filename,"rt") as file_in:
        data = json.load(file_in)

    tasks = data["tasks"]
    new_tasks = []
    for t in tasks:
        new_tasks.append({"type":"exercise","id":t})
    data["tasks"] = new_tasks

    done = data["done"]
    new_done = []
    for d in done:
        reg = {"type":"exercise","id":d["id"], "content":d}
        new_done.append(reg)

    data["done"] = new_done


    with open(filename,"wt") as file_out:
        json.dump(data, file_out)


def generate_user_data():

    lc = LabelingContext()
    lc.backup = "data/andres-backup.csv"
    for i in range(100,110):
        lc._old_add_task(str(i))

    lc.save("data/andres.json")

if __name__ == "__main__":
    print("Hello versions.")
    generate_user_data()
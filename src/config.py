import os

# Version is stored at: `labeler/_version.py`
# See also: "Standard ways to embed version into a Python project"
#VERSION = "0.3.11"

def join_path(prefix, filename):
    return os.path.join(prefix, filename)

def split_path(path):
    return os.path.split(path)


class Database:

    def __init__(self, root):

        self.root = root

        self.LABELS_PATH = join_path(self.root, "labels")

        self.EXERCISES_PATH = join_path(self.root, "exercises")

        #Execution registers
        self.EXEC_REG_PATH =join_path(self.root, "execreg")
        self.USERS_FOLDER = join_path(self.root,"users")
        self.FORMS_PATH = join_path(self.root,"forms")


    def join(self, path1, path2):
        return join_path(path1, path2)
    
    def from_root(self, rel_path):
        return join_path(self.root, rel_path)
    


DATA_PATH = "data"
MAIN_DATABASE = Database(DATA_PATH)

## Deprecated
#LABELS_PATH = join_path(DATA_PATH, "labels")
#EXERCISES_PATH = join_path(DATA_PATH, "exercises")

#Execution registers
#EXEC_REG_PATH =join_path(DATA_PATH, "execreg")
#USERS_FOLDER = join_path(DATA_PATH,"users")

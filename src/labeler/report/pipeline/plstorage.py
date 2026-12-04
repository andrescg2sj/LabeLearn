
import csv
from datetime import datetime
from labeler.utils.text.basic import escape



class Storage:

    def __init__(self, default_scope=""):
        self.default_scope = default_scope

    def store(self, key : str, value, scope : str = None):
        """
        Store a key-value pair.
        This is a default class that does nothing.
        Subclasses will provide effective implementations.

        scope: 
        """
        pass


class CSVStorage(Storage):

    COLUMNS = ["isotime","scope", "key", "value"]

    def __init__(self,filename, default_scope=""):
        super().__init__(default_scope=default_scope)
        #with open(filename, "wt") as file_out:
        self.filename = filename
        file_out = open(self.filename,"wt")
        self.csvwriter = csv.writer(file_out)

        pass

    def store(self, key : str, value, scope : str = None):
        if scope == None:
            scope = self.default_scope
        stime = datetime.now().isoformat()
        self.csvwriter.writerow([stime, scope,key, escape(value)])


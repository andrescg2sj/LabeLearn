import os
from labeler.registry.webregistry import Registry



#TODO: Should this be a sub-class of Registry
class FileIndex:

    def __init__(self, registry : Registry):
        self.registry = registry
        self.files_per_page = 50
        self.index = [] #(date, rel_path)
        self.create_index()

        pass

    #TODO: test
    def find_insert_index(self, date,start_index=0,end_index=-1):
        if len(self.index) == 0:
            return 0
        if end_index < 0:
            end_index += len(self.index)
        if self.index[start_index]["date"] > date:
            return start_index
        elif self.index[end_index]["date"] < date:
            return end_index+1
        if end_index - start_index <= 1:
            return end_index

        mid = int((start_index + end_index) / 2)
        if self.index[mid]["date"] > date:
            return self.find_insert_index(date, start_index, mid)
        return self.find_insert_index(date, mid, end_index)

        
    def get_date(self, filename):
        abs_path = self.registry.absolute_path(filename)
        return os.path.getctime(abs_path)

    def create_index(self):
        for rel_path in self.registry.walk():

            date = self.get_date(rel_path)
            i = self.find_insert_index(date)
            self.index.insert(i, {"date": date, "path":rel_path})



    def update_index(self):
        #TODO
        #iterate though file, insert
        pass
            

    def num_files(self):
        return len(self.index)
        pass

    def num_pages(self):
        return self.num_files() / self.files_per_page

    def get_sorted_filelist(self, page):
        start_index = page*self.files_per_page
        end_index = (page+1)*self.files_per_page
        return self.index[start_index:end_index]

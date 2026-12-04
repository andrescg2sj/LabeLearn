
"""

TODO:
About Registry class.
- Maybe we should talk about "virtual paths", rather than "relative paths" 
(even when they are actually implemented as relative paths).
"""

import glob
import json
import os
import shutil

from config import join_path
from labeler.registry.fileutils import unique_filename

CHUNK_SIZE = 8192

#DATA_PATH = "data"

def store_file(uploaded_file, destination_folder):
    size = 0
    filename = uploaded_file.filename
    dst_path = os.path.join(destination_folder, filename)

    with open(dst_path,"wb") as file_out: 
        while True:
            data = uploaded_file.file.read(CHUNK_SIZE) 
            if not data:
                break
            file_out.write(data)
            size += len(data)
    return size


def _build_exercise_register(exercise, reference, date):
    """
    
    date: iso format date
    """
    resource_type = "full-exercise"
    origin = {"reference": reference, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}


def _build_optimized_exercise(exercise, optimizer,precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the input content (typically, an exercise) used to generate this exercise. 
    date: iso format date
    """
    resource_type = "opt-exercise"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}

    pass

def _build_optimized_question(question, optimizer, precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: iso format date
    """
    resource_type = "opt-question"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": question}

def _build_optimized_raw_content(content, optimizer, precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: iso format date
    """
    resource_type = "opt-raw"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "content": content}



class Registry:

    def __init__(self, base_path = None,  wrap = None):
        if wrap is not None:
            self.base_path = wrap.base_path
        else:
            self.base_path = base_path


    def show(self, rel_path):
        return self.load_exercise(rel_path)
    
    def sub_registry(self, rel_path):
        sub_reg_path = self.absolute_path(rel_path)
        if not os.path.exists(sub_reg_path):
            os.makedirs(sub_reg_path)
        if not os.path.isdir(sub_reg_path):
            raise IOError("Cannot create Registry at: "+sub_reg_path)
        return Registry(sub_reg_path)
    
    def create_folders(self, rel_path):
        #TODO: this is implementation-dependent (filesystem)
        os.makedirs(self.absolute_path(rel_path), exist_ok=True)

    def copy_and_register(self, src_abs_path, rel_folder):
        """

        Returns:
            - the relative path of the registered resource 
        """
        dst_folder = self.absolute_path(rel_folder)
        shutil.copy(src_abs_path, dst_folder)
        _, filename = os.path.split(src_abs_path)
        rel_path = join_path(rel_folder, filename)
        if os.path.exists(self.absolute_path(rel_path)):
            return rel_path
        raise None
        
    #TODO: Finish
    def move(self, rel_path, target_rel_path):
        """
        Returns:
            - relative path of moved resource, or None if failed.
        """
        if self.registry.exists(target_rel_path):
            if self.registry.isdir(target_rel_path):
                
                # move
                pass
            else:
                # Error: the new reference points to an existing resource
                return self.TASK_RESULT_INVALID_PARAMETERS
        elif target_rel_path.endswith("/"):
            #create folder and move
            pass
        else:
            #split path, and change name
            pass

        

    ## -------------------------------
    ## below: read-only methods
    ## TODO: Extract to another class?
    ## ---------------------------------
    
    def relative_path(self, abs_path: str) -> str:
        if abs_path.startswith(self.base_path):
            rel_path = abs_path[len(self.base_path):]
            if rel_path.startswith("/"):
                rel_path = rel_path[1:]
            return rel_path
        elif os.path.abspath(abs_path).startswith(os.path.abspath(self.base_path)):
            rel_path = os.path.abspath(abs_path)[len(os.path.abspath(self.base_path)):]
            if rel_path.startswith("/"):
                rel_path = rel_path[1:]
            return rel_path
        raise ValueError(f"Path not inside registry: {abs_path}.")

    #TODO: deprecated?
    def load_exercise(self, rel_path):
        return self.load_resource(rel_path)
    
    def unique_filename(self, rel_path, basename, ext):
        abs_path = self.absolute_path(rel_path)
        return unique_filename(abs_path, basename, ext)
    
    def batch_format(self, items : list[str], transform = lambda x : None):
        for rel_path in items:
            exercise = self.load_exercise(rel_path)
            yield transform(exercise)


    def load_resource(self, rel_path):
        #abs_path = os.path.join(self.base_path, path)
        abs_path = self.absolute_path(rel_path)
        #print("abs_path=",abs_path)
        if os.path.exists(abs_path):
            with open(abs_path,"rt") as file_in:
                #return file_in.read()
                return json.load(file_in)
        raise IOError("Cannot load resource: "+abs_path)   
        #return None
    
    def isdir(self, rel_path):
        #abs_path = os.path.join(self.base_path, path)
        abs_path = self.absolute_path(rel_path)
        return os.path.isdir(abs_path)

    def exists(self, rel_path):
        #abs_path = os.path.join(self.base_path, path)
        abs_path = self.absolute_path(rel_path)
        return os.path.exists(abs_path)



    def joinpath(self, rel_path, filename):
        return os.path.join(rel_path,filename)

    def listdir(self, rel_path):
        #TODO: filters?
        #abs_path = os.path.join(self.base_path, path)
        abs_path = self.absolute_path(rel_path)
        return os.listdir(abs_path)
        
    
    def store_exercise(self, content, rel_path):
        #dst_folder = os.path.join(self.base_path, path)
        dst_folder = self.absolute_path(rel_path)

        store_file(content, dst_folder)
        #with open(full_path, "wt") as file_out:
        #    file_out.write(content)

    def absolute_path(self, internal_path):
        return os.path.join(self.base_path, internal_path)

    @staticmethod
    def is_pattern(rel_path):
        return "*" in rel_path

    def expand_pattern(self, rel_path_pattern):
        abs_path_pattern = self.absolute_path(rel_path_pattern)
        matched_files = glob.glob(abs_path_pattern, recursive=True)
    
        # Optionally, filter out directories (keep only files)
        matched_files = [self.relative_path(f) for f in matched_files if os.path.isfile(f)]
        return matched_files


    def walk(self):
        #TODO: implement a "walk" mechanism to iterate over the registry.
            #idea 1: use os.walk
            #idea 2: use a list as a stack, and fill it with os.listdir() for each subfolder, ...

        
        for root,_, files in os.walk(self.base_path):

            for file in files:
                dst_path = os.path.join(root,file)
                #dst_path = dst_path[len(self.base_path):]
                dst_path = self.relative_path(dst_path)

                if dst_path.startswith("/"):
                    dst_path = dst_path[1:]
                yield dst_path
        
            pass

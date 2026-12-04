
from labeler.registry.registry import Registry
import os
from config import MAIN_DATABASE

def parse_id(full_path):
    _, filename = os.path.split(full_path)
    base, _ = os.path.splitext(filename)
    number = base[len("exercise"):]
    return number




def search_exercise(exercise_id, reg : Registry = None):
    if not reg:
        reg = Registry(MAIN_DATABASE.EXERCISES_PATH)

    #reg = Registry(base_path)
    count = 0
    for file in reg.walk():
        ex_id = parse_id(file)
        #print("file='%s', ex_id='%s' exercise_id='%s' count=%d"%( file,ex_id,exercise_id, count))
        if ex_id == exercise_id:
            return file
        count += 1
    #print("debug: ex_id=%s count=%d"%(exercise_id,  count))
    return None




import json
import os
from labeler.exercises.organize import load_structure, reverse_search, slides_filenames
from config import MAIN_DATABASE
from labeler.exercises.layout import clean_question
from labeler.questions.questionio import load_questions_from_csv
from labeler.utils.text.basic import unescape
from labeler.utils.text.basic import truncate




def list_categories():
    exercises_dict = dict()
    files = slides_filenames()

    file_categories = load_structure(files)

    for filename in files:
        exercises = load_questions_from_csv(os.path.join(MAIN_DATABASE.EXERCISES_PATH, filename))
        category = reverse_search(file_categories, filename)
        
        for ex in exercises:
            exid = ex["id"]
            if exid in exercises:
                print("Warning! Duplicated id:", id)
            #exercises_dict[exid] = ex
            exercises_dict[exid] = category

    list_ids = list(exercises_dict.keys())
    list_ids.sort(key = lambda s: int(s))
    print("--- categories ---")
    for ex_id in list_ids:
        print("%s, %s" %(ex_id,exercises_dict[ex_id]))


    print("%d exercises loaded" % len(exercises_dict))



def load_exercises_test():
    exercises_dict = dict()
    files = slides_filenames()

    file_categories = load_structure(files)

    for filename in files:
        exercises = load_questions_from_csv(os.path.join(MAIN_DATABASE.EXERCISES_PATH, filename))
        category = reverse_search(file_categories, filename)
        
        for ex in exercises:
            exid = ex["id"]
            if exid in exercises:
                print("Warning! Duplicated id:", id)
            exercises_dict[exid] = ex
            #exercises_dict[exid] = category

    list_ids = list(exercises_dict.keys())
    list_ids.sort(key = lambda s: int(s))
    
    print("%d exercises loaded" % len(exercises_dict))
    print("--- exercises ---")
    for ex_id in list_ids:
        question = truncate(clean_question(unescape(exercises_dict[ex_id]["question"])),40)
        print("%s, %s" %(ex_id,question))




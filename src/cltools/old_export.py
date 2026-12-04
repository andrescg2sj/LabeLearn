

import os
from labeler.exercises.old import search_exercise
from labeler.registry.registry import Registry
from labeler.presentation.content import ContentFormatter, exercise_title

#mcq-server
#from postproc.processlabels import comparative_stats, get_comments, load_users_info, show_basic_stats

LOCAL_CORRECT_LIST = ['382', '468', '334', '95', '18', '308', '107', '137', '443', '303', '426', '546', '485', '528', '294', '390', '36', '510', '603', '220', '47', '465', '71', '611', '262', '126', '576', '339', '574', '96', '219', '317', '120', '199', '302']

LOCAL_DISAGREED_EXERCISES = ['654', '617', '55', '446', '619', '581', '286', '566']

def export_disagreed_exercises():
    output_folder = "out/disagreed_exercises"
    os.makedirs(output_folder,exist_ok=True)
    output_pattern = os.path.join(output_folder, "exercise{ex_id}.html")
    export_exercises(LOCAL_DISAGREED_EXERCISES, output_pattern)
    pass


def export_correct_exercises():
    output_folder = "out/correct_exercises"
    os.makedirs(output_folder,exist_ok=True)
    output_pattern = os.path.join(output_folder, "exercise{ex_id}.html")

    export_exercises(LOCAL_CORRECT_LIST, output_pattern)
    pass

def export_exercises(exercise_list, out_fname_pattern):

    registry = Registry("data/exercises")

    written_files = [] 
    formatter = ContentFormatter()

    #page = "<html><body>"
    #page += "<table>"
    #page += "<hd>Ejercicio</hd><hd>Comentarios</hd>"
    for ex_id in exercise_list:
        
        #path = search_exercise(ex_id)
        path = search_exercise(ex_id, registry)
        if path == None:
            print("Not found:",ex_id)
        else:
            exercise = registry.load_exercise(path)
            #TODO: Unify exercise formatting? (among mcq-server and labeler)
            page = exercise_title("Test:" + ex_id) + formatter.format_html_exercise(exercise)
            #html_ex = "" 
            #filename_out = f"out/error_exercises/exercise{ex_id}.html"
            filename_out = out_fname_pattern.format(ex_id=ex_id)
            with open(filename_out, "wt") as file_out:
                file_out.write(page)

            written_files.append(filename_out)
    return written_files

def export_error_exercises():
    #See mcq-server/genalternatives.py
    #TODO: Load ERROR_EXERCISES from labels (See info.py)
    ERROR_EXERCISES = ['181', '467', '76', '167', '604', '530', '187', '160', '361', '5', '247', '544', '601', '236']
    export_exercises(ERROR_EXERCISES, "out/error_exercises/exercise{ex_id}.html")
    

def test_search():
    registry = Registry("data/exercises")

    path = search_exercise("468", registry)
    print("path=",path)

if __name__ == "__main__":
    #export_exercises()
    #export_correct_exercises()
    #test_load_info()

    #test_search()
    #export_correct_exercises()
    export_disagreed_exercises()

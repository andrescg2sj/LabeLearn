import os
import json

CHUNK_SIZE = 8192

#DATA_PATH = "data"

from datetime import datetime

#TODO
# Consider refactoring all functions using this dictionary.
STRUCTURES = {"full-exercise": {"type": "{resource_type}",
                                "origin": "{origin}",
                                "question": '{exercise["question"]}',
                                "options": '{exercise["options"]}'},
              }


def apply_structures(**kwargs):
    #TODO
    pass

def build_exercise_register(exercise, reference, date :datetime):
    """
    
    date: iso format date
    """
    resource_type = "full-exercise"
    origin = {"reference": reference, "date":date.isoformat()}

                            

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}


def build_exercise_register_ex(exercise, pipeline, register, date:datetime):
    """
    
    date: iso format date
    """
    resource_type = "full-exercise"
    #origin = {"reference": reference, "date":date}
    reference = pipeline +"/" + register
    origin = {"reference": reference, "date":date.isoformat(), "pipeline":pipeline, "register": register}
    

    return {"type": resource_type, "origin": origin, "question": exercise["question"],
            "options": exercise["options"]}


def build_optimized_exercise(exercise, optimizer,precursor, date:datetime):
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

def build_optimized_question(question, optimizer, precursor, date):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: iso format date
    """
    resource_type = "opt-question"
    origin = {"reference": optimizer, "precursor": precursor, "date":date}
    

    return {"type": resource_type, "origin": origin, "question": question}



def build_optimized_raw_content(content, optimizer, precursor, time: datetime):
    """
    optimizer: reference of the optimizer model that generated this content 
    precursor: reference (path) to the content (typically, an exercise) used to generate this exercise.
    date: generation time
    """
    resource_type = "opt-raw"
    origin = {"reference": optimizer, "precursor": precursor, "date":time.isoformat()}
    

    return {"type": resource_type, "origin": origin, "content": content}


def file_contains_exercise(path):
    try:
        with open(path, "rt") as file_in:
            data = json.load(file_in)
            return is_exercise(data)
    except json.decoder.JSONDecodeError:
        return False
    if not path.endswith(".json"):
        return False
    return True


def is_exercise(data):
    if not "type" in data:
        return False
    if data["type"] == "full-exercise":
        if not "question" in data or not "options" in data:
            return False
    return True


def get_exercise_pipeline(exercise_data,  default="_noname"):
    origin = exercise_data["origin"]
    if "pipeline" in origin:
        return origin["pipeline"]
    if "reference" in origin:
        pline, sep, _ = origin["reference"].partition("/")
        if sep != "":
            return pline
    return default



def get_exercise_pipeline_by_path(results_filename, default="_noname"):
    with open(results_filename,"rt") as file_in:
        data = json.load(file_in)
    return get_exercise_pipeline(data)


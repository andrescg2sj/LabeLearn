import os
from labeler.presentation.content import ContentFormatter, exercise_title, format_html_raw_exercise


def export_exercise_html(exercise, rel_path="",formatter : ContentFormatter = None):

    if formatter is None:
        formatter = ContentFormatter(interactive=False, highlight=True)
    

    if exercise["type"] == "full-exercise":
        html = exercise_title("Test: "+rel_path) + formatter.format_html_exercise(exercise)
    elif exercise["type"] == "opt-raw":

        content = exercise["content"]
        if not content:
            content = ""
        html = exercise_title("Test: " + rel_path) + format_html_raw_exercise(content)
    else:
        print(f'Unknown content type: {exercise["type"]}')
        html = ""
        pass
    return html


# Tasks:
#
# - [ ] Show exercises
#   - [x] Extract pipeline from exercise
#   - [ ] organize exercises by pipeline 
# - [ ] SHow exercises with labels
#
#

# Debug:
# - "optimized/synt/ex187-rALL.json"
# - Labels path points to the file itself.

# show exercises




def parse_register(reference):
    parts = reference.split(";")
    ref_attributes = dict()
    for part in parts:
        key, sep, value = part.partition(":")
        if sep == ":":
            ref_attributes[key] = value
    return ref_attributes


def get_ex_id(exercise_data):
    if "origin" in exercise_data:
        if "register" in exercise_data["origin"]:
            attributes = parse_register(exercise_data["origin"]["register"])
            if "exercise-id" in attributes:
                return attributes["exercise-id"]
        elif "reference" in exercise_data["origin"]:
            pline, sep, register = exercise_data["origin"]["reference"].partition("/")
            if sep == "/":
                attributes = parse_register(register)
                if "exercise-id" in attributes:
                    return attributes["exercise-id"]

    return None


def sanitize_filename(plinename):
    if "/" in plinename:
        _, plinename = os.path.split(plinename)

    if "." in plinename:
        plinename, _ = os.path.splitext(plinename)
    return plinename


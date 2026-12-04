#
# See: mcqfactory/trunk/postproc/reformat.py


import csv
import json
from config import MAIN_DATABASE
#from labeler.registry.registry import Registry
#ex_registry = Registry(MAIN_DATABASE.EXERCISES_PATH)

from labeler.questions.question import single_answer_from_labeled_options
from labeler.report.old_elist import EX_REGISTRY
from labeler.report.pipeline.storageutils import CSVStorageReader
from labeler.report.tables import Table
from labeler.utils.text.basic import unescape
from labeler.utils.text.basic import END_LINE
import re

BLOCK_MARKER = "```"
CODE_BLOCK_PTN =BLOCK_MARKER + r"(python)?([\w\W]*?)```"
#BLOCK_MARKER_LEN = len(BLO)

CODE_BLOCK_MATCHER = re.compile(CODE_BLOCK_PTN)

def exercise_to_text(filename_in, ex_reg=EX_REGISTRY):
     
    exercise = ex_reg.load_exercise(filename_in)
    text = exercise["question"] + END_LINE
    options = single_answer_from_labeled_options(exercise["options"])
    text +=  "Answer: " + options["answer"] + END_LINE*2

    for dist in options["distractors"]:
        text += "Distractor: "+ dist + END_LINE*2  
    return text


def exercise_to_text_file(filename_in, filename_out):


    with open(filename_out, "wt") as file_out:
        text = exercise_to_text(filename_in)
        file_out.write(text)

        
# See: https://stackoverflow.com/questions/67991430/how-to-extract-text-between-triple-quotes-using-regular-experssion-in-python#67991558
# alternative: return my_string.split("```")[1]
def extract_code_block(markdown):
    match = CODE_BLOCK_MATCHER.search(markdown)
    if match:
        return match.group(2)
    #print("No match")
    return None

def split_text_code(markdown):
    """Separate question text from code in an exercise"""
    match = CODE_BLOCK_MATCHER.search(markdown)
    if match:
        text = markdown[:match.start(2)-len(BLOCK_MARKER)]
        return text, match.group(2)
    return markdown, None

def extract_markdown_parts(md_string: str): 
    """
    Extracts the text and code block from a markdown-formatted string.


    Args:
    md_string (str): Input string containing markdown text and code block.


    Returns:
    tuple: (text_part, code_block, language)
    text_part (str) - The text outside the code block
    code_block (str) - The code inside the ``` markers
    language (str) - The language specified after ``` (if any)
    """
    pattern = r"```(\w+)?\n([\s\S]*?)```"
    match = re.search(pattern, md_string)


    if not match:
        return md_string, None, None


    language = match.group(1) or ""
    code_block = match.group(2).strip()


    # Remove the code block from the text
    text_part = re.sub(pattern, "", md_string).strip()


    return text_part, code_block, language


EXERCISE_ELEMENTS = ["text", "code","answer", "distractor1", "distractor2", "distractor3"]

def get_exercise_elements(exercise) -> dict:
    elements = {}

    #TODO: extract code block
    #text, code = split_text_code(exercise["question"])
    text, code, _ = extract_markdown_parts(exercise["question"])
    elements["text"] = text
    elements["code"] = code

    org_options = single_answer_from_labeled_options(exercise["options"])
    elements["answer"] = unescape(org_options["answer"]).strip()
    for i, dist in enumerate(org_options["distractors"],1):
        dist_text =  unescape(dist).strip()
        elements[f"distractor{i}"] = dist_text

    return elements

def exercise_as_row(exercise) -> list:
    elements = get_exercise_elements(exercise)
    return [elements.get(h,"") for h in EXERCISE_ELEMENTS]        
    

class DiskRegistry:

    def load_exercise(rel_path):
        abs_path = rel_path
        with open(abs_path,"rt") as file_in:
        #return file_in.read()
            return json.load(file_in)



def exercises_as_table(input_filenames: list[str], registry=None) -> Table:
    headers = ["filename"] + EXERCISE_ELEMENTS
    if registry is None:
        registry = DiskRegistry()
    table = Table(names = headers)
    for filename in input_filenames:
        exercise_data = registry.load_exercise(filename)
        row = [filename] + exercise_as_row(exercise_data)
        #csvwriter.writerow(row)
        table.add_row(row)
    return table


def table_to_csv(table: Table, file_out):
    csvwriter = csv.writer(file_out)
    headers = table.headers()
    csvwriter.writerow(headers)
    for row in table.rows():
        csvwriter.writerow(row)
    

    


def format_exercises_to_csv(input_filenames : list[str], filename_out : str):
    table = exercises_as_table(input_filenames)
    with open(filename_out, "w") as file_out:
        table_to_csv(table, file_out)


def extract_idea(execreg_filename: str):
    csr = CSVStorageReader(execreg_filename)
    return csr.get("idea")
    


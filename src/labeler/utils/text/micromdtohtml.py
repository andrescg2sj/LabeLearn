#llaserver
import re

from labeler.presentation.interaction import CopiableBlock
from labeler.utils.text.basic import END_LINE

pattern = r'^\d+\.\s(.*)$'
num_det = re.compile(pattern)

INLINE_PATTERN = re.compile("`([^`]*)`")

def format_inline_code(text):
    result = INLINE_PATTERN.search(text)
    while result is not None:
        text = text[:result.start(0)] + "<code>" + result.group(1) + "</code>"+ text[result.end(0):]
        result = INLINE_PATTERN.search(text)
    return text


class CodeFormatter:


    def open_pre(self):
        return '<pre>' + END_LINE

    def close_pre(self):
        html = "</pre>" + END_LINE
        return html


    def format(self, code):
        """
        Docstring for format
        
        :param self: Description
        :param code: Description
        """
        return self.open_pre() + code + self.close_pre()
    

class CopiableCodeFormatter(CodeFormatter):


    def __init__(self):
        self.copiable = CopiableBlock()

    def open_pre(self):
        return self.copiable.open_block() + super().open_pre()

    def close_pre(self):
        html = super().close_pre() + self.copiable.close_block() + END_LINE
        return html

    

    

        


class uConverter:

    def __init__(self,numbers=True, formatter : CodeFormatter = None):
        self.numbers = numbers
        self.formatter = CodeFormatter() if formatter is None else formatter


    def process(self, lines):
        output = ""
        previous = ""
        status = ""
        code = False
        para = False
        code_buffer = ""


        for line in lines:
            trimmed = line.strip()
            num_list = None
            if self.numbers:
                num_list = num_det.match(trimmed)
            if trimmed.startswith("```"):
                if code:
                    output += self.formatter.format(code_buffer)
                code = not code
            elif code:
                code_buffer += line + END_LINE
            elif trimmed.startswith("- "):
                if status == "":
                    status = "ul"
                    output+="<ul>"+END_LINE
                output += "<li>" + trimmed[2:] + "</li>" + END_LINE
            elif num_list:
                if status == "":
                    status = "ol"
                    tail = "</ol>"+END_LINE
                    if output.endswith(tail):
                        output = output[:-len(tail)] + "<br />"
                    else:
                        output+="<ol>"+END_LINE
                output += "<li>" + num_list.groups()[0] + "</li>" + END_LINE
            elif len(trimmed) > 0:
                if previous.strip() == "":
                    output +="<p>" 
                    para = True
                output += format_inline_code(trimmed) + END_LINE
            else:
                if status != "":
                    output += f"</{status}>" + END_LINE
                    status = ""
                if para:
                    output += "</p>" + END_LINE
                    para = False

            

            previous = line
        if para:
            output += "</p>" + END_LINE
        return output

    def convert_text(self, text):
        return self.process(text.splitlines())



    
#DEPRECATED
def process(lines):
    output = ""
    previous = ""
    status = ""
    code = False
    para = False

    for line in lines:
        trimmed = line.strip()
        num_list = num_det.match(trimmed)
        if trimmed.startswith("```"):
            if code:
                output += "</pre>" + END_LINE
            else:
                output += "<pre>" + END_LINE
            code = not code
        elif code:
            output += line + END_LINE
        elif trimmed.startswith("- "):
            if status == "":
                status = "ul"
                output+="<ul>"+END_LINE
            output += "<li>" + trimmed[2:] + "</li>" + END_LINE
        elif num_list:
            if status == "":
                status = "ol"
                tail = "</ol>"+END_LINE
                if output.endswith(tail):
                    output = output[:-len(tail)] + "<br />"
                else:
                    output+="<ol>"+END_LINE
            output += "<li>" + num_list.groups()[0] + "</li>" + END_LINE
        elif len(trimmed) > 0:
            if previous.strip() == "":
                output +="<p>" 
                para = True
            output += trimmed + END_LINE
        else:
            if status != "":
                output += f"</{status}>" + END_LINE
                status = ""
            if para:
                output += "</p>" + END_LINE
                para = False
        

        previous = line
    if para:
        output += "</p>" + END_LINE
    return output

def convert_text(text):
    return process(text.splitlines())

def convert_file(filename):
    with open(filename, "rt") as input:
        #data = input.read()
        return process(input)


def test_re(text):
    para = re.compile("\\S.*")
    
    x = para.search(text)
    if x:
        print(x.group())


def example():

    text = """
    This is my text.

    This is a paragraph. With different sentences.
    - These are
    - items in 
    - a list.

    1. Here is
    2. A numbered
    3. List

    ```
    This.is.a(piece,"of code")
    More.lines(here)
    ```

    More text.
    """

    print(process(text.splitlines()))


if __name__ == "__main__":

    filename = "storage/student1/20240306-124544-chatgpt.txt"
    #convert(filename)
    example()



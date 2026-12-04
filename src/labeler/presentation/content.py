from labeler.presentation.interaction import CopiableBlock
from labeler.questions.question import single_answer_from_labeled_options
from labeler.utils.text.micromdtohtml import CodeFormatter, CopiableCodeFormatter, uConverter
from labeler.utils.text.basic import unescape


from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

SIMPLE_CONV = uConverter(False)
COPIABLE_CONV = uConverter(False, formatter = CopiableCodeFormatter())
#converter = uConverter(False)

class HighlightCodeFormatter(CodeFormatter):

    def __init__(self, copiable=True):
        self.lexer = get_lexer_by_name("python", stripall=True)
        self.formatter = HtmlFormatter(cssclass="source")
        self.copiable = copiable
        self.blockgen = CopiableBlock()

    def get_styles(self):
        return self.formatter.get_style_defs()


    def format(self, code):
        html_code = highlight(code, self.lexer, self.formatter)
        if self.copiable:
            return self.blockgen.open_block() + html_code + self.blockgen.close_block()
        return html_code
    

def remove_para(html):
    prefix = "<p>"
    if html.startswith(prefix):
        html = html[len(prefix):]
    suffix = "</p>"    
    if html.endswith(suffix):
        html = html[:-len(suffix)]
    return html

def exercise_title(text):
    return f'<h2>{text}</h2>' 


class ContentFormatter:

    def __init__(self, interactive=True, highlight=True):
        self.interactive = interactive
        self.highlight = highlight
        self.code_formatter = CodeFormatter()

        if highlight:
            self.code_formatter = HighlightCodeFormatter(copiable=interactive)
        elif interactive:
            self.code_formatter = CopiableCodeFormatter()
        self.converter = uConverter(numbers=False,formatter=self.code_formatter)
     
    
    def get_styles(self):
        if isinstance(self.code_formatter, HighlightCodeFormatter):
            return self.code_formatter.get_styles()
        return "No Style"
            


    def format_html_exercise(self, exercise):
        """
        Expected structure:

        {"question" : text_of_question, "options: [{"label": "A", "text": ... , "score": ...}, ...]]]}

        
        Convert to:

        ```
        {"question" : text_of_question, "answer": correct_answer, "distractors": "[wrong_answer_1, ... , wrong_answer_3]}
        ```
        """ 
        #html_exercise =f'<h2>Test: id#{identifier}</h2>' 
        html_exercise = ""
        
        #show exercise
        html_exercise += "<div>"
        html_exercise += "<p><strong>Pregunta:</strong>" + self.converter.convert_text(exercise["question"]) + "</p>"
        org_options = single_answer_from_labeled_options(exercise["options"])

        html_answer = remove_para(self.converter.convert_text(org_options["answer"]).strip())
        html_exercise += "<hr><p><strong>Respuesta:</strong>" + html_answer + "</p><hr>"
        for dist in org_options["distractors"]:
            html_dist =  remove_para(self.converter.convert_text(dist).strip())
            html_exercise += "<p><strong>Distractor:</strong>" + html_dist + "</p>"
        html_exercise += "</div>"
        return html_exercise




    def format_html_opt_content(self, content):
        """
        Expected structure:

        {"question" : text_of_question, "reference": {...} ]}

        Other possibilities?
        
        """ 
        #html_content =f'<h2>Test: id#{contentid}</h2>' 
        html_content = ""
        #show contents
        if "question" in content:
            html_content += "<div>"
            html_content += "<p><strong>Pregunta:</strong>" + self.converter.convert_text(unescape(content["question"])) + "</p>"

        if "content" in content:
            html_content += "<div>"
            html_content += "<p><strong>Contenido:</strong>" + self.converter.convert_text(unescape(content["content"])) + "</p>"


        if "options" in content:    
            org_options = single_answer_from_labeled_options(content["options"])

            html_answer = remove_para(self.converter.convert_text(unescape(org_options["answer"]).strip()))
            html_content += "<hr><p><strong>Respuesta:</strong>" + html_answer + "</p><hr>"
            for dist in org_options["distractors"]:
                html_dist =  remove_para(self.converter.convert_text(unescape(dist).strip()))
                html_content += "<p><strong>Distractor:</strong>" + html_dist + "</p>"
            html_content += "</div>"
        return html_content




def format_html_raw_content(content):

    html = "<h2>Raw content</h2>"
    html +="<pre>" + content + "</pre>"
    return html


def format_html_raw_exercise(content):

    #html =f'<h2>Test: id#{contentid}</h2>' 
    html ="<pre>" + content + "</pre>"
    return html

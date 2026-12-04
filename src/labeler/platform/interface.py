from labeler.platform.labels import LabelingContext
from labeler.presentation.html import columns


USER_HOME = "/user"


RETURN_LINK = f'<br><a href="{USER_HOME}">inicio</a>'
LOGIN_REQUIRED = 'No tiene acceso a esta página (es necesario loguearse). ' + RETURN_LINK

DEFAULT_BODY_TEMPLATE = "res/html/body-template.html"

BODY_TEMPLATES = {"left" : "res/html/body-template-left.html",
                 "right":  "res/html/body-template-right.html"}


def default_navigation_pane(context : LabelingContext = None):
    if context:
        if context.current < 0:
            #id_list = [task["id"] for task in context.done]
            pane = '<a href="/navigate?move=prev">&lt;prev</a>' + " | " + '<a href="/navigate?move=next">sig&gt;</a><br>'
            pane += "<p>"
            pane += "Explorando tareas completadas:<br>"

            #pane += "["+ id_list[context.current] + "] "
            pane += "(%d de %d)" % (len(context.done)+context.current+1, len(context.done))
            pane += "</p>"
            pane += RETURN_LINK
        else:
            pane = '<a href="/navigate?move=prev">&lt;prev</a><br>'
            pane += "<p>"
            pane += "Realizando tareas asignadas:<br>"
            #pane += " ["+ context.tasks[0]["id"] + "] " +  truncate(self.task_list(context.tasks[1:],separator=" "),20)
            pane += "Quedan %d tareas" % len(context.tasks)
            pane += "</p>"
            pane += RETURN_LINK
        return pane
    return '<a href="/navigate?move=prev">&lt;prev</a>' + " | " + '<a href="/navigate?move=next">sig&gt;</a><br>'



def simple_form_layout(left_panel, main_content):

        html_head = """
        <html><head>
            <style>
            td {
                vertical-align: top;
            }
            </style>
            </head>
            <body>
        """

        return html_head + "<h2>Custom review</h2>" + columns(left_panel, main_content)+ "</body></html>"


#Obs: this type hinting produces errors in some python versions
#def template_form_layout(left_panel, main_content, previous_styles="") -> tuple[str, str]:
def template_form_layout(side_panel, main_content, previous_styles="", side = "left"):
    body_template = DEFAULT_BODY_TEMPLATE

    if side in BODY_TEMPLATES:
        body_template = BODY_TEMPLATES[side]
     
    with open(body_template, "rt") as file_in:
        html_template = file_in.read()
        
    with open("res/css/custom_style.css", "rt") as style_file:
        style = style_file.read()


    html_template = html_template.replace("<side-panel-content />", side_panel)
    html_template = html_template.replace("<exercise-content />", main_content)

    html_template = html_template.replace("/*<previous-styles />*/", previous_styles)

    return  html_template, style

def page_template(page_content, style = "", scripts = ""):
    with open("res/html/main-template.html", "rt") as file_in:
        html_template = file_in.read()

    html_template = html_template.replace("/*<previous-styles />*/", style)
    html_template = html_template.replace("/*<inserted-script />*/", scripts)
    html_template = html_template.replace("<body-content />", page_content)
    return html_template


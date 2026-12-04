# Session managing example.
# See: https://chatgpt.com/share/252a878f-e987-4a61-9248-9d1183df68f7

#TODO update(), updateopt(), both referencing to set_labels(), does not seem very robust.

import base64
import csv
from datetime import datetime
from io import StringIO
import json
from deprecation import deprecated
from labeler.exercises.organize import slides_filenames
from labeler.forms.form import FORM_SCRIPTS, format_data, gen_move_tag, render_form
from labeler.forms.formserver import FormServer
from labeler.platform.exercisebrowser import FileIndex
from labeler.platform.interface import LOGIN_REQUIRED, RETURN_LINK, USER_HOME, default_navigation_pane, page_template, template_form_layout
from labeler.platform.labels import LabelingContext
from labeler.platform.legacy import LegacyServer
from labeler.platform.taskmanager import TaskManager
from labeler.platform.uploadmanager import UploadManager
from labeler.platform.usermanager import UserManager
from labeler.platform.usermgrserver import UserManagerServer
from labeler.platform.users import User
from labeler.presentation.html import columns, tag, ulist, ordered_list
from labeler.presentation.interaction import CLIPBOARD_SCRIPTS
from labeler.questions.questionio import load_questions_from_csv
from labeler.registry.webregistry import  WebRegistry, adapt_exercise
import os
from random import shuffle, randint
import cherrypy
from cherrypy.lib import static
import logging

from labeler.exercises.layout import clean_exercise, clean_question
from labeler.presentation.content import ContentFormatter, exercise_title, format_html_raw_content
from labeler.report.ctxmgr import ContextQuerier
from labeler.report.exportcsv import CSVExporter
from labeler.report.exporthtml import HtmlExporter
from labeler.report.exportjson import JSONExporter
from labeler.report.queryext import ExtendedQuerier
from labeler.report.querylabels import DBQuerier
from labeler.utils.text.basic import truncate, unescape

DEFAULT_STYLE = """
    td {
        vertical-align: top;
    }
    pre { border-style: solid; border-width: 1px; }
    #submitBtn {
        display : none;
    }

"""


SCRIPTS = FORM_SCRIPTS + CLIPBOARD_SCRIPTS

def empty_action():
    raise NotImplementedError("You should not be here")

cherrypy.tools.auth = cherrypy.Tool('before_handler', empty_action)



def label_opt_form(label_opt,action="/updateopt",move=None):

    checked_errors = ["",""]
    checked_errors[label_opt["errors"]] = "checked"

    checked_improved = ["",""]
    checked_improved[label_opt["improved"]] = "checked"

    move_tag = gen_move_tag(move)


    form = f""" <form method="POST" action="{action}">
                <p>¿Es válida como pregunta?</p>
                <input type="radio" name="errors" value="False" {checked_errors[False]}><label for="False">No se ven errores</label></input><br>
                <input type="radio" name="errors" value="True" {checked_errors[True]}><label for="True">Contiene errores</label></input><br>
                <p>Mejora respecto del original:</p>
                <input type="radio" name="improved" value="False" {checked_improved[False]}><label for="False">No mejora</label></input><br>
                <input type="radio" name="improved" value="True" {checked_improved[True]}><label for="True">Mejora</label></input><br>
                <br>
                <p>Comentarios generales:</p>
                <textarea  name="comments" rows="4" cols="50">{label_opt["comments"]}</textarea><br>
                {move_tag}
                <button type="submit">update</button>
                </form>"""
    return form

    pass

def labels_form(labels,action="/update",move=None):

    checked_errors = ["",""]
    checked_errors[labels["errors"]] = "checked"

    checked_diff = [""]*3
    checked_diff[labels["difficulty"]-1] = "checked"
    
    move_tag = ""
    if move:
        move_tag = f'<input type="hidden" name="move" value="{move}">'

    form = f""" <form method="POST" action="{action}">
                <p>¿Es válida como pregunta?</p>
                <input type="radio" name="errors" value="False" {checked_errors[False]}><label for="False">No se ven errores</label></input><br>
                <input type="radio" name="errors" value="True" {checked_errors[True]}><label for="True">Contiene errores</label></input><br>
                <p>Dificultad:</p>
                <input type="radio" name="difficulty" value="1" {checked_diff[0]}><label for="1">Fácil</label></input><br>
                <input type="radio" name="difficulty" value="2" {checked_diff[1]}><label for="2">Medio</label></input><br>
                <input type="radio" name="difficulty" value="3" {checked_diff[2]}><label for="3">Difícil</label></input><br>
                <br>
                 <label for="tags">tags:</label>
                <input type="text" name="tags" value="{labels["tags"]}"> 
                <p>Comentarios generales:</p>
                <textarea  name="comments" rows="4" cols="50">{labels["comments"]}</textarea><br>
                {move_tag}
                <button type="submit">update</button>
                </form>"""
    return form



class WrapperContextQuerier(ContextQuerier):

    def __init__(self, usermgr : UserManager):
        self.user_manager = usermgr
        self.labels_registry = self.user_manager.label_registry


    def get_context(self, user: User) -> LabelingContext:
        if self.user_manager.context_ready(user):
            return user.context
        self.user_manager.load_user_info(user)
        return user.context
            

class LabelServer(UserManagerServer):

    def __init__(self, task_manager : TaskManager , config=dict()):
        super().__init__(user_manager=task_manager,config=config)
        self.taskMgr = task_manager
        self.layout_mode = "default" #vs. template

        self.registry = WebRegistry(wrap=self.taskMgr.registry)
        self.formatter = ContentFormatter(interactive=True,highlight=True)
        self.review = FormServer(self.registry, self.formatter)


        self.legacy = LegacyServer(self.registry)
        self.uploadMgr = UploadManager(self.taskMgr.database)


        # Register the tool
        cherrypy.tools.auth = cherrypy.Tool('before_handler', self.auth_tool)


    def get_db_querier(self):
        return DBQuerier(user_mgr=self.taskMgr, 
                         ctx_qrr=WrapperContextQuerier(self.taskMgr),
                         ex_registry=self.taskMgr.registry, 
                         formmgr=self.review.formmgr)

        #return self.taskMgr.get_db_querier()

    #TODO: extract "tasks" operations to a different class?
    @cherrypy.expose
    def addtask(self, username, path, form=""):
        #TODO: authentication
        
        result = self.taskMgr.op_addtask(username, path, form)
        if result == self.taskMgr.TASK_RESULT_OK:
                return "Done." + RETURN_LINK
        elif result == self.taskMgr.TASK_RESULT_INVALID_USER:
            return "Invalid user." + RETURN_LINK
        elif result == self.taskMgr.TASK_RESULT_INVALID_RESOURCE:
            return "Invalid resource." + RETURN_LINK
        else:
            return "Unknown status." + RETURN_LINK

    @cherrypy.expose
    def cleartasks(self, username):
        #TODO: authentication
        result = self.taskMgr.op_cleartasks(username)
        if result == self.taskMgr.TASK_RESULT_OK:
            return f"Tasks cleared for user '{username}'.<br>" + RETURN_LINK
        elif result == self.taskMgr.TASK_RESULT_INVALID_USER:
            return "Invalid user." + RETURN_LINK
        else:
            return "Unknown status." + RETURN_LINK



    def format_resource(self, path, title_text=None):
        exercise = self.registry.load_exercise(path)
        if title_text:
            html_title = exercise_title(title_text)
        else:
            html_title = exercise_title("Resource:"+ path)
        if exercise:
            if exercise["type"] == "full-exercise":
                #TODO: exercise number
                return html_title + self.formatter.format_html_exercise(adapt_exercise(exercise))  + "<br />"
            elif exercise["type"].startswith("opt"):
                return html_title + self.formatter.format_html_opt_content(exercise)
            return f"Cannot display resource: {path}" 
        return "Resource not found" 


    #legacy/deprecated
    @cherrypy.expose
    def browse(self, page=0):
        if self.is_logged_in():
            #user = self.get_logged_in_user()
            self.keep_session_alive()

            num_page = int(page)
            html = "<html><body>page %d of %d |" % (num_page +1, self.legacy.exercise_index.num_pages())
            if num_page > 0:
                html += f'<a href="browse?page={num_page-1}">prev</a> '
            if num_page < self.legacy.exercise_index.num_pages() - 1:
                html += f'<a href="browse?page={num_page+1}">next</a>'
            
            html += "<br>\n"
            html += f'<a href="{USER_HOME}">inicio</a>\n'
            html += "<br>\n"
            html += "<table>"
            html += "<tr><th>date</th><th>path</th></tr>"
            filelist = self.legacy.exercise_index.get_sorted_filelist(page=num_page)
            for entry in filelist:
                s_date = datetime.fromtimestamp(entry["date"]).strftime("%Y-%m-%d")
                html += f'<tr><td>{s_date}</td><td><a href="explore?path={entry["path"]}">{entry["path"]}</a></td></tr>'

            html += "</table>"

            html += "</body></html>"

            #TODO: 
            #get_sorted_exercise_list(offset)
            return html
        return LOGIN_REQUIRED


    @staticmethod
    def simple_navigation(back_link = None):
        html = ""
        if back_link is not None:
            html += f'<a href="{back_link}">Volver</a><br />'
        html += RETURN_LINK
        return html


    @cherrypy.expose
    def explore(self, path="", back=None):
        """
        Args:
            - path: relative path to resource
            - back: back link (to previous page) 
        """
        if self.is_logged_in():
            #user = self.get_logged_in_user()
            self.keep_session_alive()

            res_type = self.registry.get_type(path)
            if res_type == "folder":
                return self.registry.index_folder(path)  + self.simple_navigation(back_link=back)
            return self.format_resource(path) + self.simple_navigation(back_link=back)

        return LOGIN_REQUIRED







    #TODO: deprecated?
    def show_profile(self, user):
        #return super().show_profile(user)
        accomplished = "" 
        tasks_num = ""
        start_link = ""
        try:
            #tasks =  "%d [%s] "% (len(user.context.tasks), truncate(self.task_list(user.context.tasks),40))
            tasks_num =  f"({len(user.context.tasks)})"
 
            start_link = '<a href="/navigate?jump=0">continuar revisión</a>'
        except: #user.tasks does not exist
            pass
        content = f"""<h2>Página principal</h2>
        <p>Opciones</p>
        <ul>
        <li>{start_link}</li>
        <li>Ver lista de <a href="tasks/">Tareas propuestas</a> {tasks_num}</li>
        <li>Tareas realizadas: {accomplished}: <a href="/completed">revisar</a> (<a href="/simplecompleted">vista simple</a>)</li>
        <li>Ver <a href="/browse">listado ordenado</a> ejercicios.</li>
        <li><a href="/explore">Explorar</a> árbol de ficheros de ejercicios.</li>
        <li>Subir contenido: <a href="/uploadform">subir</a>.</li>
        <li>Ver: <a href="/review/listforms">formularios</a>.</li>
        </ul>
        """
        return content
    

    #old. See show_completed_page()
    def simple_show_completed(self, user : User):
        # mostrar una tabla con las tareas
        # user.context.done
        page = "<html><body>"
        page += RETURN_LINK
        page += "<table>"
        #page += "<tr><th>ID</th><th>errores</th><th>difficulad</th><th>etiquetas</th><th>comentarios</th></tr>"
        #page += "<tr><th>ID</th><th>tipo</th><th>errores</th></tr>"
        headers = ["ID", "tipo","ruta", "datos"]
        page += tag("tr", "".join([tag("th", col) for col in headers]))
        for i, task in zip(range(-len(user.context.done),0),user.context.done):
            cells = []
            #TODO: show other types. 
            if user.context.is_done(task):
                #labels = user.context.load_labels(task["labels-path"])
                labels = user.context.get_labels(task)
            else:
                #legacy
                labels = task["content"]

            table_index = i+len(user.context.done) + 1
            cells.append(f'<a href="/navigate?jump={i}">{table_index}</a>')
            cells.append(task["type"])
            cells.append(task["path"])
            if "errors" in labels:
                cells.append(labels["errors"])
            else:
                cells.append("-")
            #cells.append(str(labels["difficulty"]))
            #cells.append(truncate(labels["tags"],10))
            #cells.append(truncate(labels["comments"],20))
            page += tag("tr", "".join([tag("th", col) for col in cells]))
        page += "</table>"


        page += "</body></html>"
        return page
    

    def group_tasks_by_form(self, tasks):
        tasks_by_form = {}
        for task in tasks:
            formname = task.get("form","default")
            if formname not in tasks_by_form:
                tasks_by_form[formname] = []
            tasks_by_form[formname].append(task)
        return tasks_by_form
    
    def show_task_group(self, tasks, formname):
        # Show tasks for a specific form
        html = f"<h2>Tasks for form: {formname}</h2>"
        html += "<ul>"
        for task in tasks:
            html += f"<li>{task['path']}</li>"
        html += "</ul>"
        return html

    def show_task_group_expanded(self, tasks, formname):
        # Show tasks for a specific form
        html = f"<h2>Tasks for form: {formname}</h2>"
        return html
    

    def csv_report_selected(self, username, formname, page, select_task):

        user = self.get_user(username)
        if not self.usrMgr.context_ready(user):
            return "CSV not available."
        paginator = user.context.get_done_paginator()
        if isinstance(select_task, str):
            select_task = [select_task]
        page_tasks = paginator.get_page(int(page)+1)

        selected_tasks = [page_tasks[int(i)] for i in select_task]

        tasks_by_form = self.group_tasks_by_form(selected_tasks)

        for task in selected_tasks:
            if not task in tasks_by_form[username]:
                return "Tasks and form mismatch."

        dbquerier = self.get_db_querier()
        csvexp = CSVExporter.form_dbquerier(dbquerier)

        output = StringIO()

        paths = [task["path"] for task in selected_tasks]
        field_ids = self.review.formmgr.get_all_field_ids(formname)

        csv = csvexp.export_stacked_fields(self, paths, formname, field_ids, output, [username])

        return csv

    


    # ----- Simple Basic-Auth Authentication Tool -----

    def check_auth(self):
        """Returns True if the Authorization header is valid."""
        auth_header = cherrypy.request.headers.get('Authorization')

        if not auth_header or not auth_header.startswith('Basic '):
            return False

        # Decode base64 credentials
        encoded_credentials = auth_header.split(' ', 1)[1].strip()
        decoded_bytes = base64.b64decode(encoded_credentials)
        decoded_str = decoded_bytes.decode('utf-8')

        username, password = decoded_str.split(':', 1)
        adminUser = self.usrMgr.get_secure_user(username, password)
        return adminUser is not None

        #return username == required_username and password == required_password



    def auth_tool(self):
        """CherryPy tool that enforces authentication."""
        
        if not self.check_auth():
            cherrypy.response.headers['WWW-Authenticate'] = 'Basic realm="Secure Area"'
            raise cherrypy.HTTPError(401, "Authentication required")

    def export_data(self, exercises : list[str], username : str, formname : str) -> dict:
        dbquerier = self.get_db_querier()
        ext_querier = ExtendedQuerier.from_dbquerier(dbquerier)
        data = ext_querier.get_labels_with_form(formname,username)
        
        
        found =  set(exercises).intersection(data.keys())
        not_found = set(exercises).difference(data.keys())

        #jexp = JSONExporter(ext_querirer)
        #field_ids = self.review.formmgr.get_all_field_ids(formname)
        #return jexp.export_stacked_fields(exercises, formname, field_ids, [username])
        return {
            "found": {exercise: data[exercise] for exercise in found},
            "not_found": list(not_found)
        }


    def search_exercises(self, username : str, formname : str) -> list[str]:
        dbquerier = self.get_db_querier()
        ext_querier = ExtendedQuerier.from_dbquerier(dbquerier)
        return ext_querier.get_exercises_reviewed_with_form(formname, username)



    @cherrypy.expose
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @cherrypy.tools.auth()    # <--- Require auth
    def datareport(self):
        #if "files" in 
        input_json = cherrypy.request.json
        
        if "export" in input_json:
            export_cmd = input_json["export"]
            return self.export_data(export_cmd["exercises"], export_cmd["username"], export_cmd["formname"])
        elif "search" in input_json:
            req = input_json["search"]
            return self.search_exercises(req["username"], req["formname"])

        return {"result": "Nothing to do."}



    def show_report(self, user, page, select_task: list):
        
        paginator = user.context.get_done_paginator()
        if isinstance(select_task, str):
            select_task = [select_task]
        page_tasks = paginator.get_page(int(page)+1)

        selected_tasks = []
        unavailable = []
        for item in select_task:
            i = int(item)
            if i >= 0 and i < len(page_tasks):
                selected_tasks.append(page_tasks[i])
            else:
                unavailable.append(item)


        tasks_by_form = self.group_tasks_by_form(selected_tasks)

        dbquerier = self.get_db_querier()
        ext_querirer = ExtendedQuerier.from_dbquerier(dbquerier)
        hexp = HtmlExporter(ext_querirer)

        html = ""
        for formname, tasks in tasks_by_form.items():
            field_ids = self.review.formmgr.get_all_field_ids(formname)
            #html_group = self.show_task_group(tasks, formname)

            paths = [task["path"] for task in tasks]
            html_group = hexp.stacked_fields_to_html(paths, formname, field_ids, [user.username])
            html += html_group

        html += "<br /><p>Unavailable indexes:" + ", ".join(unavailable) + "</p>"

        return "<html><body>" + \
            "<h2>Selected tasks</h2>" + \
            html + \
            RETURN_LINK + \
            "</body></html>"


    @cherrypy.expose
    def report(self, page, select_task=[]):
        if not self.is_logged_in():
            return LOGIN_REQUIRED
        
        user = self.get_logged_in_user()
        self.keep_session_alive()

        return self.show_report(user, page, select_task)



    def show_completed_page(self, user: User, page_num=0):
        paginator = user.context.get_done_paginator()

        html = "<html><body>page %d of %d |" % (page_num +1, paginator.num_pages)
        if page_num > 0:
            html += f'<a href="completed?page={page_num-1}">prev</a> '
        if page_num < paginator.num_pages - 1:
            html += f'<a href="completed?page={page_num+1}">next</a>'

        html += "<br>\n"
        html += f'<a href="{USER_HOME}">inicio</a>\n'
        html += "<br>\n"

        tasks = paginator.get_page(page_num+1)
        html += f"<form method='POST' action='/report'>"

        html += "<input type='submit' value='Show details'>"
        html += f"<input type='hidden' name='page' value='{page_num}'>"

        html += "<table>"
        html += "<tr><th>select</th><th>path</th><th>form</th></tr>"
        for i, task in enumerate(tasks):
            checkbox = f'<input type="checkbox" name="select_task" value="{i}">'
            html += f'<tr><td>{checkbox}</td><td><a href="explore?path={task["path"]}">{task["path"]}</a></td><td>{task.get("form", "(default)")}</td></tr>'
            #s_date = datetime.fromtimestamp(entry["date"]).strftime("%Y-%m-%d")
            #html += f'<tr><td>{s_date}</td><td><a href="explore?path={entry["path"]}">{entry["path"]}</a></td></tr>'

        html += "</table>"
        html += "</form>"

        html += "</body></html>"

    
        return html


    @cherrypy.expose
    def completed(self, page=0):
        """
        Show list of completed tasks, by page.

        Parameters:
        - page: the number of the page to be shown, if there are more than one.
        """
        if self.is_logged_in():
            user = self.get_logged_in_user()
            self.keep_session_alive()

            return self.show_completed_page(user, page_num=int(page))
        return LOGIN_REQUIRED

    @cherrypy.expose
    def simplecompleted(self):
        if self.is_logged_in():
            user = self.get_logged_in_user()
            self.keep_session_alive()

            return self.simple_show_completed(user)
        return LOGIN_REQUIRED

    @staticmethod
    def format_task(task):
        return f'({task["type"]}) <a href="/explore?path={task["path"]}&back=/tasks">{task["path"]}</a> form:{task.get("form", "(default)")}'
        

    @cherrypy.expose
    def tasks(self):
        if self.is_logged_in():
            user = self.get_logged_in_user()
            self.keep_session_alive()
            html = f"<p>User: {user.username}</p>"
            html += ordered_list([self.format_task(task) for task in user.context.tasks])
            html += RETURN_LINK
            return html
        return LOGIN_REQUIRED




    @cherrypy.expose
    def generatetasks(self):
        if self.is_logged_in():
            user = self.get_logged_in_user()
            exercises = list(self.exercises.keys())
            shuffle(exercises)
            self.taskMgr.create_context(user, exercises[:5])
            self.taskMgr.save_user_info(user)
            #user.tasks = 
            self.keep_session_alive()
            return 'Se te asignó una lista de tareas: ' + ",".join(user.context.tasks) +'<br><a href="/">return</a>'
        return LOGIN_REQUIRED

    @cherrypy.expose
    def update(self,errors,difficulty,tags,comments,move=None):
        if self.is_logged_in():
            user = self.get_logged_in_user()
        
            labels = {}
            #TODO: Is there a more elegant way? Do we need labels["id"] anyway?
            #labels["id"] = user.context.tasks[user.context.current]["id"]
            labels["path"] = user.context.tasks[user.context.current]["path"]
            labels["errors"] = (errors == "True")
            labels["difficulty"] = int(difficulty)
            labels["tags"] = tags
            labels["comments"] = comments

            
            result = user.context.set_labels(labels)
            logging.info("store labels:", result)
            if not result:
                logging.info("current:", user.context.current)
                logging.info("done:", len(user.context.done))
                self.keep_session_alive()
                return 'No se pudieron registrar los datos. \
                    Hay tests anteriores sin revisar.<br><a href="/navigate?jump=0">continuar</a>'
            self.taskMgr.save_user_info(user)

            self.keep_session_alive()
            return self.navigate(move)
        return LOGIN_REQUIRED


    @cherrypy.expose
    def updateopt(self,errors, improved, comments, move=None):
        if self.is_logged_in():
            self.keep_session_alive()
            user = self.get_logged_in_user()

            #store data
            labels = {}
            labels["errors"] = (errors =="True")
            labels["improved"] = (improved == "True")
            labels["comments"] = comments

            result = user.context.set_labels(labels)
            logging.info("store labels:", result)
            if not result:
                logging.info("current:", user.context.current)
                logging.info("done:", len(user.context.done))
                self.keep_session_alive()
                return 'No se pudieron registrar los datos. \
                    Hay tests anteriores sin revisar.<br><a href="/navigate">continuar</a>'
            self.taskMgr.save_user_info(user)

            self.keep_session_alive()
            return self.navigate(move)


        return LOGIN_REQUIRED


    @cherrypy.expose
    def updatecustom(self,**kwargs):
        if self.is_logged_in():
            user = self.get_logged_in_user()
    
            #TODO: refactor all this: format_data(), etc.
            logging.debug("receiving form data")
            formname = kwargs["formname"]
            form = self.review.formmgr.forms[formname]

            data = format_data(form, kwargs)

            #TODO: Refactor
            logging.debug("updating data:")
            logging.debug(data)
            result = user.context.set_labels(data)
            self.taskMgr.save_user_info(user)

            logging.debug("result:"+str(result))


            move = kwargs.get("move")
            self.keep_session_alive()
            return self.navigate(move)
        return LOGIN_REQUIRED


    def navigation_pane(self, context : LabelingContext = None):
        return default_navigation_pane(context)

    def user_nav_pane(self, user : User):
        if user:
            return self.navigation_pane(user.context)
        return self.navigation_pane()


    def label_page(self, exercise, labels, user=None, exercise_id=""):
        clean_exercise(exercise)
        html_exercise = exercise_title("Test:") + self.formatter.format_html_exercise(exercise)

        #TODO: suggested tags


        form = labels_form(labels,move="next")

        navigation = self.user_nav_pane(user)
        page = """<html>"""
        page +="<body><table><tr><td>" +  form + "<hr>" +navigation+ "</td><td>" + html_exercise + "</td></tr></table>" 
        page += '<a href="/">home</a>'
        page += "</body></html>"
        return page



    def errorpage(self, error_msg):
        page = "<h2>Ocurrión un error inesperado</h2>"
        page += "<p>Error: " + error_msg+ "</p>"
        page += RETURN_LINK
        #TODO: store data
        return page


    def summary(self, user):
        page = "<h2>Secuencia de tareas finalizada</h2>"
        if len(user.context.done) > 0:
            page += f"<p>{len(user.context.done)} ejercicios revisados</p>"
            #page += '<a href="/download?content=backup">descargar copia (csv)</a><br>'
        else:
            page += "Todavía no se ha revisado ningún ejercicio."
        page += f'<a href="{USER_HOME}">inicio</a><br>'
        #TODO: store data




        return page

    
    @cherrypy.expose
    def download(self, content=None):
        """Send file to the HTTP client accessing ``/download`` URI."""
        
        if self.is_logged_in():

            
            user = self.get_logged_in_user()
            #test
            if content == "backup":
                path = os.path.abspath(user.context.backup)
            else:
                path = os.path.abspath(user.storage)

            #path = os.path.join(DATA, 'pdf_file.pdf')
            #path = user.filename
            self.keep_session_alive()

            return static.serve_file(path, 'application/x-download',
                                     'attachment', os.path.basename(path))
        return "Sin acceso."


    #TODO: better name? 'navigate()'?
    @cherrypy.expose
    def navigate(self,move=None,jump=None,changeside=None):

        if self.is_logged_in():
            logging.debug(f"navigate. move={move} jump={jump}")
            
            user = self.get_logged_in_user()
            self.keep_session_alive()

            logging.debug(f"current: {user.context.current} tasks:{len(user.context.tasks)}")
            if changeside is not None:
                user.context.change_side(changeside)

            if move == "prev":
                if not user.context.go_back():
                    return self.defaultpage(user)
                
            elif move == "next":
                if not user.context.advance():
                    return self.summary(user)
            elif jump:
                index = int(jump)
                user.context.jump(index)
            elif user.context.current == 0 and len(user.context.tasks) == 0:
                return self.summary(user)

        #TODO: 
        return self.labelsetup(user)
        #return self.label()
        #return self.labelopt()


    def label_ex_setup(self, user, task):
        content_path = task["path"]
        if user.context.is_done(task):
            #labels = task["labels-path"]
            #user.context.load_task(task["labels-path"])
            labels = user.context.get_labels(task)
        else:
            logging.info("Exercise. No labels")
            #TODO: Do we need "id" inside labels anymore?
            labels = {"path": content_path, "errors":False, "difficulty":2, "tags":"","comments": ""}
            
            #TODO: default tags
            if content_path in self.legacy.default_tags:
                logging.info("(TODO) default tags: %s"% content_path)
                #labels["tags"] = self.legacy.default_tags[contentid]
        
        #exercise = self.exercises[contentid]
        exercise = self.registry.load_exercise(content_path)

        page = self.label_page(exercise, labels,user, exercise_id=content_path)
        #exercise = self.find_exercise(exerciseid)
        return page
    
    def label_opt_setup(self, user, task):
        content_path = task["path"]
        #if "content" in task:
        if user.context.is_done(task):
            #labels = task["content"]
            #labels = user.context.load_labels(task["labels-path"])
            labels = user.context.get_labels(task)
        else:
            logging.info("Optimized. No labels")
            labels = {"errors":False, "improved":False, "comments": ""}

        #TODO: remove
        #content = self.contents[contentid]
        content = self.registry.load_exercise(content_path)

        if content == None:
            return f"Contenido no encontrado ({content_path})" + RETURN_LINK
        page = self.label_opt_page(content_path, content,labels,user)
        return page


    def add_default_tags(self, reference, form, labels, container):
        if container and "default-labels" in container:
            def_labels = container["default-labels"]
            labels["tags"] = def_labels["tags"]

        elif reference in self.legacy.default_tags:
            for field in form["fields"]:
                if field["field_id"] == "tags" and field["type"] == "textfield":
                    labels["tags"] = self.legacy.default_tags[reference]
        


    def customform(self,user, task, task_index):
        #TODO: Refactor
        # - Remove user?
        # - create "NavigationContext" object? Or just pass LabelingContext?
        # See: labefl_ex_setup(), label_opt_setup(). Both receive a "task" object as parameter.
        #cf. ServerForm.review()
        logging.debug("Build review interface")
        reference = task["path"]
        if "form" in task:
            formname = task["form"]
        else:
            logging.info("no formname.")
            #TODO: Clearer way to handle this exception
            formname = list(self.review.formmgr.forms.keys())[0]
        logging.debug("form:"+formname)
        form = self.review.formmgr.forms[formname]

        container = self.registry.load_resource(reference)

        cnt_type = container["type"]

        #TODO: extract to function
        if cnt_type == "opt-raw":
            logging.debug("opt-raw: build project")
            html_content = format_html_raw_content(container["content"])
            #if "content" in task:
        elif cnt_type == "full-exercise":
            #TODO: container structure is not uniform across content types.
            html_content = exercise_title(f"Revisión: {task_index}") + \
                 f"[Referencia: {reference}]<br />"+ \
                self.formatter.format_html_exercise(container)
            #TODO: other types
        else:        
            return "Custom form. Cannot handle content type: %s. %s" % (cnt_type, RETURN_LINK) 

        if user.context.is_done(task):
            #labels = task["content"]
            #labels = user.context.load_labels(task["labels-path"])
            labels = user.context.get_labels(task)
        else:
            labels = form["defaults"]
            #TODO:
            self.add_default_tags(reference, form, labels, container)

        html_form = render_form(form,formname, labels)
        nav_pane = self.user_nav_pane(user)
        logging.debug("returning")

        panel_side = user.context.get_settings("review-panel-side")
        new_side = "left" if panel_side == "right" else "right"
        change_side = f'<a href="/navigate?changeside={new_side}">[&lt;&gt;]</a><br />' 

        html_content, style = template_form_layout(change_side + html_form +"<hr>"+ nav_pane, html_content,side=panel_side)
        return page_template(html_content, DEFAULT_STYLE + style +self.formatter.get_styles(), SCRIPTS)
        #return simple_form_layout(html_form +"<hr>"+ nav_pane, html_content)


    #TODO: is it good design to pass the user?
    def labelsetup(self,user):
        if not user.context.task_is_available():
            return 'No hay tareas que mostrar. <a href="/">volver</a>'
            
        try:
            #contentid, labels = user.context.get_id_labels()
            task = user.context.get_task()
            if "form" in task:
                logging.info("Custom review form")
                return self.customform(user, task, user.context.get_task_index())


            if task["type"] == "exercise" or task["type"] == "full-exercise":
                return self.label_ex_setup(user, task)
            elif task["type"].startswith("opt-"):
                return self.label_opt_setup(user, task)

            else: # TODO .e.g. task["type"] = "optimized", ...
                return f'Pendiente de implementar (type:{task["type"]}) . <a href="/">volver</a>'
                pass 

        except RuntimeError as e:
            return self.errorpage("Error retrieving task:" + str(e))
        


    #TODO: Refactor? Extract 
    @cherrypy.expose
    def label(self):

        """
        
        labels  = {"id": (str), "errors": (bool), "difficulty": (int), "tags": (str), "comments": (str) }
        """
        if self.is_logged_in():

            
            user = self.get_logged_in_user()
            self.keep_session_alive()
            return self.labelsetup(user)
            
        return LOGIN_REQUIRED
        


    """         clean_exercise(exercise)
            html_exercise = format_html_exercise(exercise)

            #TODO: suggested tags


            form = labels_form(labels,move="next")

            navigation = self.navigation_pane(user) 
            page ="<table><tr><td>" +  form + "<hr>" +navigation+ "</td><td>" + html_exercise + "</td></tr></table>" 
            page += '<a href="/">home</a>'
    """

    def label_opt_page(self, contentid, content, labels,user=None):
        #see label_page()
        html_content = exercise_title("Revisión:") + self.formatter.format_html_opt_content(content)#TODO
        form = label_opt_form(labels,move="next")

        navigation = self.user_nav_pane(user) 

        page ="<table><tr><td>" +  form + "<hr>" +navigation+ "</td><td>" + html_content + "</td></tr></table>" 
        page += '<a href="/">home</a>'

        return page


    #TODO: Do we need to expose this method? Do we even need the method? 
    @cherrypy.expose
    def labelopt(self):
        if self.is_logged_in():
            self.keep_session_alive()
            user = self.get_logged_in_user()

            return self.labelopt_setup(user)
        return LOGIN_REQUIRED




    @cherrypy.expose
    def uploadform(self):

        if self.is_logged_in():
            self.keep_session_alive()
            user = self.get_logged_in_user()
            return """<h2>Upload a file</h2>
            <form action="upload" method="post" enctype="multipart/form-data">
            filename: <input type="file" name="myFile" /><br />
            <input type="submit" value="Enviar" />
            </form>"""
        

        return LOGIN_REQUIRED

    #upload removed
    

    #TODO: in HTTP, are username and password normally given in a header field?
    # See method `datareport()`.
    @cherrypy.expose
    def autoupload(self, file, category, username, password,assign=None, form=None):
        """
        - file: 
        - category: may contain'result' or 'execution'
            'result': the output of a pipeline
            'execution': the output of a pipeline
        """
        user = self.usrMgr.get_secure_user(username, password)
        if user:
              
            #Receive a file upload at ``/autoupload`` URI.
            out = """<html>
            <body>
                myFile filename: %s<br />
                myFile mime-type: %s<br />
                <a href="/">volver</a>
            </body>
            </html>"""

            #size = self.uploadMgr.store_file(file)
            try:
                resources = self.uploadMgr.auto_store_file(file,category, username)
                
                
                #TODO: refactor uploadmanager.py to include registry?
                logging.debug(f'Uploaded resources: results: {len(resources["result"])}, ex.registers: {len(resources["execution"])} ')

                if assign is None:
                    return "WARNING! No username given. Task NOT ASSIGNED." + RETURN_LINK
                if form is None:
                    return "WARNING! No formname given. Task NOT ASSIGNED." + RETURN_LINK


                #if assign != username:
                #    #logging.warning(f"Could not assign task to user {assign}. Permission denied.")
                #    return f"WARNING! Could not assign task to user {assign}. Permission denied." + RETURN_LINK
                    
                if category == "result":
                    if len(resources["result"]) > 0:
                        logging.warning("Multiple results. Processing first only.")
                    rel_path =  resources["result"][0]

                    #TODO: maybe this should go inside UserManager.get_user(...)
                    self.taskMgr.op_addtask(assign, rel_path, form)
                    return out % (rel_path, file.content_type)
                elif category in ("tar", "targz"):
                    #TODO: add all files in digest
                    for rel_path in resources["result"]:
                        self.taskMgr.op_addtask(assign, rel_path, form)


                    return f'Tasks assigned: {len(resources["result"])}' + RETURN_LINK

                else:
                    logging.warning("invalid category")
                    return f"Resource uploaded but not assigned. ({category})" + RETURN_LINK

            except IOError as e:
                logging.warning(str(e))
                return "An error occurred: " + str(e)
        return "Incorrect credentials." + RETURN_LINK

    



    @cherrypy.expose
    def testlabel(self):
        exerciseid = list(self.exercises.keys())[0]
        label = {"id": exerciseid, "errors":True, "difficulty":3, "tags":"variables,bucles","comments": "buen ejercicio"}

        exercise = self.exercises[exerciseid]
        clean_exercise(exercise)

        return self.label_page(exercise, label,exercise_id=exerciseid)



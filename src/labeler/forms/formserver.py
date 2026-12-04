from config import MAIN_DATABASE
from labeler.forms.io import FormManager
from labeler.forms.form import render_form
from labeler.presentation.html import ulist
from labeler.presentation.html import columns
from labeler.registry.registry import Registry
import cherrypy

from labeler.presentation.content import ContentFormatter, format_html_raw_content
import logging

"""
Form specification:

title: str

description: str. What is this from for.

Fields:
field_id: str, num_options: int, labels: list

defaults: default values.
"""


#TODO: Should "field_id" be the key of a dictionary, instead of a value?


MODULE_LINK = '<a href="/review">Back</a>'
ROOT_LINK = '<a href="/">Home</a>'

#TODO: remove
SAMPLE_PATH = "data/exercises/optimized/synt"

class FormServer:

    def __init__(self, registry: Registry, formatter : ContentFormatter = None):
        self.registry = registry
        self.formmgr = FormManager(MAIN_DATABASE.FORMS_PATH) #FIXME: database as parameter
        self.formmgr.load_forms()
        self.formatter = ContentFormatter() if formatter is None else formatter

        #FIXME: deprecated
        self.page = 0
        #self.content = [os.path.join(SAMPLE_PATH,filename) for filename in os.listdir(SAMPLE_PATH)]
        self.data = []




    @cherrypy.expose
    def index(self):
        return """Review Module.<br> 
        <a href="review">start</a><br>
        <a href="">test</a><br>
        <a href="/">home</a><br>
        """
    
    @cherrypy.expose
    def listforms(self):
        return ulist(self.formmgr.forms.keys()) + "<br>" + ROOT_LINK
    
    
    @cherrypy.expose
    #deprecated
    def form(self):
        return "Deprecated." + MODULE_LINK
        #return render_form(form, data)

    
    @cherrypy.expose
    #TODO: If this content was previously reviewed, how to retrieve those data?
    def review(self,reference,formname=None):
        logging.debug("Build review interface")
        if not formname:
            logging.info("no formname.")
            formname = list(self.formmgr.keys())[0]
        form = self.formmgr[formname]
        #logging.debug("formname:", formname)
        #if self.page >= len(self.content):
        #    return "Finished!"+ MODULE_LINK

        container = self.registry.load_resource(reference)
        #with open(self.registry.load, "rt") as file_in:
        #    container = json.load(file_in)
        cnt_type = container["type"]
        if cnt_type == "opt-raw":
            html_content = format_html_raw_content(container["content"])
            html_form = render_form(form,formname, form["defaults"])
            return "<h2>Custom revnavigate?jump=0iew</h2>" + columns(html_form, html_content)
        if cnt_type == "full-exercise":
            html_content = self.formatter.format_html_exercise(container["content"])
            html_form = render_form(form,formname, form["defaults"])
            return "<h2>Custom review</h2>" + columns(html_form, html_content)
        #TODO: other types
        return "Form Server. Cannot handle content type: %s. %s" % (cnt_type, MODULE_LINK) 




if __name__ == '__main__':


    #cherrypy.server.socket_host = "192.168.137.1"

    #LINUX_COMUNIDAD_IP = "192.168.90.159"
    #cherrypy.server.socket_host = LINUX_COMUNIDAD_IP
    
    #cherrypy.server.socket_port = 41317
    #cherrypy.quickstart(FormServer())

    cherrypy.quickstart(FormServer(), '/review')


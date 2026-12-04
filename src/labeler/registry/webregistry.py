

import sys
from labeler.registry.registry import Registry

sys.path.append("../../labeler/")

from labeler.presentation.content import ContentFormatter, exercise_title


RETURN_LINK = '<br><a href="/">return</a>'

def adapt_exercise(exercise):
    adapted = {"question": exercise["question"], "options":exercise["options"]}
    adapted["id"] = exercise["origin"]["reference"]
    return adapted





class WebRegistry(Registry):

    def __init__(self, base_path = None, wrap :Registry = None, formatter : ContentFormatter = None):
        super().__init__(base_path=base_path, wrap=wrap)
        #self = Registry("data/exercises")
        self.formatter = ContentFormatter() if formatter is None else formatter

    def format_folder(self, path):
        elements = self.listdir(path)

        page = f"<p>path: {path}</p>"
        page += "<ul>"
        for elem in elements:
            link = self.joinpath(path, elem)
            page += f"""<li><a href="explore?path={link}">{elem}</a></li>"""
        page += "</ul>"
        return page

    def index(self):
        return """Hello <br>
        <a href="uploadform">upload</a><br>
        <a href="show">start</a>"""    

    def index_folder(self, path):
        return self.format_folder(path)

    def get_type(self, path):
        if self.isdir(path):
            return  "folder"
         
        exercise = self.load_exercise(path)
        if exercise:
            return exercise["type"]
        return "None"
    
    def can_show(self, resource_type):
        return resource_type in ["folder","full-exercise", "opt-exercise"]


    def show(self,path=""):
        if self.isdir(path):
            return  self.index_folder(path) 

        exercise = self.load_exercise(path)
        if exercise:
            return exercise_title("Test:"+path) + self.formatter.format_html_exercise(adapt_exercise(exercise)) + RETURN_LINK
        return "Resource not found" + RETURN_LINK
    

        
    def uploadform(self):
        return """<h2>Upload a file</h2>
            <form action="upload" method="post" enctype="multipart/form-data">
            filename: <input type="file" name="uploadedFile" /><br />
            <input type="hidden" name="path" value="test" />
            <input type="submit" />
            </form>"""

    
    def upload(self, uploadedFile, path):
        self.store_exercise(uploadedFile, path)
        return self.show(path=path)



import json
import os

from config import MAIN_DATABASE

#TODO: Use Registry?
FORM_DATA = MAIN_DATABASE.from_root("forms")

def get_form_path(formname):
    return os.path.join(FORM_DATA, formname+".json")

#TODO: deprecated?
def load_form_from_file(filename):
    with open(filename, "rt") as file_in:
        return json.load(file_in)

#TODO: Use Registry/FormManager?
def load_form(formname):
    filename = get_form_path(formname)
    return load_form_from_file(filename)



class FormManager:
    """
    Form manager.
    """
    def __init__(self, forms_path):
        self.forms_path = forms_path
        self.forms = dict()
        self.load_forms()

    def get_form_path(self, formname):
        """
        Get the path to a form.
        """
        return os.path.join(self.forms_path, formname+".json")

    def load_form(self, formname):
        """
        Load a form from the forms path.
        """
        filename = self.get_form_path(formname)
        #print("Loading form:", filename)
        return load_form_from_file(filename)

    def load_forms(self):
        for filename in os.listdir(self.forms_path):
            base, _ = os.path.splitext(filename) 
            path = os.path.join(self.forms_path, filename)
            self.forms[base] = load_form_from_file(path)

    def get_all_field_ids(self, formname):
        form = self.forms.get(formname)
        if not form:
            return []
        return [field["field_id"] for field in form.get("fields",[])]

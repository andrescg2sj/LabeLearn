
"""
Export labels
"""

import json
import os
from config import MAIN_DATABASE, Database, join_path, split_path
from labeler.forms.form import select_fields
from labeler.forms.io import FormManager, load_form

from labeler.platform.usermanager import UserManager
from labeler.registry.registry import Registry
from labeler.report.ctxmgr import ContextQuerier
from labeler.report.querylabels import DBQuerier
from labeler.report.tables import Column, Table, as_row




class ExtendedQuerier(DBQuerier):

    def __init__(self, database : Database = None, user_mgr : UserManager = None, ctx_qrr : ContextQuerier = None, ex_registry : Registry = None, formmgr : FormManager = None):
        super().__init__(database, user_mgr, ctx_qrr, ex_registry, formmgr)

    @staticmethod
    def from_dbquerier(dbquerier : DBQuerier):
        
        return ExtendedQuerier(dbquerier.database, dbquerier.usrMgr, dbquerier.ctxQrr, dbquerier.ex_registry, dbquerier.formmgr)


    @staticmethod
    def exercise_to_exreg_path(rel_path):
        location, filename = split_path(rel_path)
        
        prefix = "result"
        suffix = ".json"
        if not filename.startswith(prefix):
            return None
        filename = "execreg"+ filename[len(prefix):]
        if not filename.endswith(suffix):
            return None
        filename = filename[:-len(suffix)] + ".csv"
        return join_path(location, filename)



    def select_prx_labels_for(self, exercise_ref, username, formname):
        labels = self.get_prx_labels(exercise_ref)
        #print("querying labels for user {username}, exercise:", exercise_ref)
        #print("labels ->", list(labels.keys()))
        #print(" username:", username)
        #print(" formname:", formname)
        if username:
            if username in labels:
                selected = labels[username]
                #print("selected:", selected)
                #TODO: Could not an user label an exercise with different forms?
                if formname:
                    
                    #TODO: we need to load from user label registry (see querylabels: lbl_registry)
                    if get_labels_form(selected) == formname:
                        return selected
                #TODO: rethink this
                return selected
            #print("user not found:", username)
            return None
        return labels
   


    def get_users_prx_labels(self, exercise_path, usernames:list):
        labels = self.get_prx_labels(exercise_path)
        selected = {}
        for username in usernames:
            if username in labels:
                selected[username] = labels[username]
        return selected

    def load_form(self, formname):
        """
        Load the form with the given name.
        """
        return self.formmgr.load_form(formname)
    

    def load_labels_for(self, ref_path, username):
        #print("load labels. ref_path:", ref_path)
        #FIXME: this line doesn't make sense.
        userReg = self.ctxQrr.labels_registry.sub_registry(username)
        return userReg.load_resource(ref_path)

    def get_labels_data_row(self, prx_labels, username, fields):
        for item in prx_labels:

            if "labels-path" in item:
                ref = item["labels-path"]
                #FIXME: See get_labels_path_for
                data = self.load_labels_for(ref, username)
                assert data is not None, f"Labels not found: {ref}"
                return labels_data_to_row(fields, data)
            
            elif "content" in item:
                data = item["content"]
                return labels_data_to_row(fields, data)
        raise ValueError("Unknown format for label proxy")




    def get_labels_with_form(self, formname: str, username:str) -> dict:
        """
        Return all label data reviewed by username correspoding to the given formname

        Args:
            formname (str): name of the form
            username (str): name of the user that reviewed the exercises

        Returns:
            dictionary that associates an exercise reference to its labels: {reference1: {"field1": value1, ...},  reference2 : { ...}, ...}
        """

        #folder = self.get_labels_path_for(username)
        userReg = self.ctxQrr.labels_registry.sub_registry(username)
        #label_registry = self.ele.eq.label_registry
        result = {}
        for reference in userReg.walk():
            labels = userReg.load_resource(reference)
            if formname == get_labels_form(labels):
                metadata = labels["metadata"]
                if "src-path" in metadata:
                    ex_rel_path = metadata["src-path"]
                    result[ex_rel_path] = labels
        return result
    
    def get_exercises_reviewed_with_form(self, formname, username):
        """
        Return all label data reviewed by username correspoding to the given formname

        Args:
            formname (str): name of the form
            username (str): name of the user that reviewed the exercises

        Returns:
            dictionary that associates an exercise reference to its labels.
        """

        exercise_labels = self.get_labels_with_form(formname, username)
        return list(exercise_labels.keys())



        #return {reference:  for reference in userReg.walk() if get_labels_form(userReg.load_resource(reference)) == formname]


    def _get_labelrefs_with_form(self, formname, username):
        """
        Return all label data reviewed by username correspoding to the given formname
        """

        #folder = self.get_labels_path_for(username)
        userReg = self.ctxQrr.labels_registry.sub_registry(username)
        #label_registry = self.ele.eq.label_registry
        

        #paths = [os.path.join(folder, filename) for filename in os.listdir(folder)]
        return [reference for reference in userReg.walk() if get_labels_form(userReg.load_resource(reference)) == formname]


    def get_stacked_table(self, exercise_paths : list, form, field_ids: list, usernames : list[str]):
        fields = select_fields(form, field_ids)


        headers = ["exercise"] +field_ids + ["username"]
        
        table = Table(headers)

        #rows = []
        print(f"Iteration over exercises (N={len(exercise_paths)})")
        for ex_path in exercise_paths:
            print("exercise:", ex_path)
            prx_labels_dict = self.get_users_prx_labels(ex_path, usernames)
            #users = [usrnm for usrnm in usernames if usrnm in labels]
            for username in prx_labels_dict:
            
                data_row = self.get_labels_data_row(prx_labels_dict[username], username, fields)
                pass
                output_row = [ex_path] + data_row + [username]
                #rows.append(output_row)
                table.add_row(output_row)
                    
        return table



#TODO: registry?
def load_labels(filename):
    with open(filename, "rt") as file_in:
        return json.load(file_in)


#TODO: should be done with a registry
def get_labels_path_for(username):
    return os.path.join(MAIN_DATABASE.LABELS_PATH, username)

#TODO: use Registry
def get_abs_labels_path(ref,username):
    return os.path.join(get_labels_path_for(username),ref) 


def get_labels_form(labels_data):
    if "metadata" in labels_data:
        metadata = labels_data["metadata"]
        if "form" in metadata:
            return metadata["form"]
    return None


def get_labels_prx_with_form(formname, username):
    """
    Return all label data reviewed by username correspoding to the given formname
    """

    folder = get_labels_path_for(username)

    paths = [os.path.join(folder, filename) for filename in os.listdir(folder)]
    return [path for path in paths if get_labels_form(load_labels(path)) == formname]
    

def labels_data_to_row(fields, data):
    return as_row(fields, data)


#TODO: Input data: list or table?
def get_data(label_files : list, fields : list):
    """
    files: list of paths (str) to labels files.
    fields: list of fields: {"field_id": ..., "type": ..., "label": ... , ...}
    """
    rows = []
    for path in label_files:
        data = load_labels(path) 
        row = labels_data_to_row(fields, data)
        rows.append(row)
    return rows




def get_files_as_table(fields, label_files):
    """
    Each row contains the labels data for a given exercise.
    """
    rows = get_data(label_files, fields)

    table = Table(fields)
    table.add_rows(rows)

    files_col = Column(name="file")
    files_col.add_all(label_files)

    table.add_column(files_col, 0)
    return table


def get_form_as_html(files, fields):
    table = get_files_as_table(fields, files)
    return table.to_html()




def filter_labels_by_usernames(labels_dict, usernames: list):
    return {username: labels_dict[username] for username in usernames}

            


def get_field_ids_by_type(form, field_type):
    fields = form["fields"]
    return [f["field_id"] for f in fields if f["type"] == field_type]


def get_checkboxes_ids(form):
    return get_field_ids_by_type(form, "checkbox")

def get_radio_ids(form):
    return get_field_ids_by_type(form, "radio")




def get_comment(eq: ExtendedQuerier, labels_prx, username):
    for item in labels_prx:
        if "labels-path" in item:
            ref_path = item["labels-path"]
            
            labels_data = eq.load_labels_for(ref_path, username)

            #comments.append(data["comments"])
            return labels_data["comments"]



def get_accumulated_checkbox_data(dbquerier : ExtendedQuerier, fields, prx_labels_dict, usernames):
    chbx_row = [0]*len(fields)
    users_row = [0]*len(usernames)
    for j, username in enumerate(usernames):
        if username in prx_labels_dict:
            users_row[j] = 1
            prx_labels = prx_labels_dict[username]
            for item in prx_labels:


                data_row = dbquerier.get_labels_data_row(prx_labels, username, fields)

                for i, piece in enumerate(data_row):
                    if piece:
                        chbx_row[i] += 1
    return chbx_row, users_row


#def export_stacked_fields_ext(dbquerier : ExtendedQuerier, exercise_paths, formname, field_ids: list, out_filename, usernames, format="html"):#
    #form = dbquerier.load_form(formname)
    #assert form is not None, f"Form {formname} not found."
    #export_stacked_fields_given_form(dbquerier, exercise_paths, form, field_ids, out_filename, usernames, format)




#def export_stacked_fields_given_form(dbquerier : ExtendedQuerier, exercise_paths, form, field_ids: list, out_filename, usernames, format="html"):
#    raise NotImplementedError("Use CSVExporter or HTMLExporter classes instead.")
#    table = get_stacked_table(dbquerier, exercise_paths, form, field_ids, usernames)
#               
#    if format == "csv":
#        write_table_to_csv(table, out_filename)
#    elif format == "html":
#        write_table_to_html(table, out_filename)
#        pass


class UserComment:

    def __init__(self, user, comment):
        self.user = user
        self.comment = comment




def extract_comments(eq : ExtendedQuerier, ex_path, usernames):
    
    labels = eq.get_users_prx_labels(ex_path, usernames)

    user_cmt_lst = []

    for j, username in enumerate(usernames):
        if username in labels:
            
            labels_prx = labels[username]

            comment = get_comment(eq, labels_prx, username)
            
            user_cmt_lst.append(UserComment(username, comment))


    while len(user_cmt_lst) < 3:
        user_cmt_lst.append(UserComment("-",""))
    return user_cmt_lst


def extract_checkboxes(eq : ExtendedQuerier, ex_path, usernames):
    #TODO: see extract_comments
    pass



def find_comments(eq: ExtendedQuerier, exercise_paths, usernames):
    user_cmt_mtx =[]

    for ex_path in exercise_paths:

        #reviewers, comments = extract_comments(ex_path, usernames)
        user_cmt_lst = extract_comments(eq, ex_path, usernames)
        user_cmt_mtx.append(user_cmt_lst)
    return user_cmt_mtx


def find_checkboxes(eq: ExtendedQuerier, exercise_paths, usernames):
    user_cmt_mtx =[]

    for ex_path in exercise_paths:

        #reviewers, comments = extract_comments(ex_path, usernames)
        user_cmt_lst = extract_checkboxes(eq, ex_path, usernames)
        user_cmt_mtx.append(user_cmt_lst)
    return user_cmt_mtx



def check_field_ids(formname, field_ids):
    form = load_form(formname)
    #fields = select_fields(form, field_ids)
    valid_field_ids = [item["field_id"] for item in form["fields"]]
    for fid in field_ids:
        if not fid in valid_field_ids:
            print("Invalid field-id:", fid)
            return False
    return True




#DEPRECATED ==========================
def get_label_data_as_row(abs_label_file: str, fields: list):
    with open(abs_label_file, "rt") as file_in:
        data = json.load(file_in)
    return as_row(fields, data)

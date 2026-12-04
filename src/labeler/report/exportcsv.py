



import csv
from labeler.forms.form import select_fields
from labeler.report.exerciselist import ExerciseListExporter
from labeler.report.queryext import ExtendedQuerier, find_comments, get_accumulated_checkbox_data, get_checkboxes_ids, get_files_as_table
from labeler.report.querylabels import DBQuerier
from labeler.report.reformat import table_to_csv
from labeler.report.tables import Table

def write_table_to_csv(table: Table, filename: str):
    with open(filename, "wt") as file_out:
        table_to_csv(table, file_out)



def export_comments_to_csv(exercise_paths, user_cmt_mtx, out_filename):

    with open(out_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)

        headers = ["exercise", "user1", "user2", "user3", "comment1","comment2","comment3"]
        csvwriter.writerow(headers)
        for path, user_cmt_lst in zip(exercise_paths,user_cmt_mtx):
            reviewers = []
            comments = []
            for uc in user_cmt_lst:
                reviewers.append(uc.user)
                comments.append(uc.comment)

            output_row = [path] + reviewers + comments
            csvwriter.writerow(output_row)




class CSVExporter(ExerciseListExporter):

    def __init__(self, eq : ExtendedQuerier):
        super().__init__(eq)


    def export_all_for_user_and_form(self, formname, username, file_out):
        dbquerier = self.eq
        #export_stacked_fields(self.eq, ex_path_lst, formname, field_ids, out_filename, usernames, format)
        form = dbquerier.load_form(formname)
        assert form is not None, f"Form {formname} not found."
        #export_stacked_fields_given_form(dbquerier, exercise_paths, form, field_ids, out_filename, usernames, format="csv")
        #table = get_stacked_table(dbquerier, ex_path_lst, form, field_ids, usernames)
        raise NotImplementedError("get table")
        return table_to_csv(table, file_out)


    def export_stacked_fields(self, ex_path_lst, formname, selected_field_ids, file_out, usernames : list):
        table = self.get_stacked_fields(ex_path_lst, formname, selected_field_ids, usernames)
        return table_to_csv(table, file_out)



    def export_stacked_fields_to_file(self, ex_path_lst, formname, field_ids, out_filename, usernames):
        with open(out_filename, "w") as file_out:
            self.export_stacked_fields(ex_path_lst, formname, field_ids, file_out, usernames)


def export_stacked_checkboxes_to_csv(dbquerier : ExtendedQuerier, exercise_paths, formname, out_filename, usernames):

    form = dbquerier.load_form(formname)
    assert form is not None, f"Form {formname} not found."
    field_ids = get_checkboxes_ids(form)

    table = dbquerier.get_stacked_table(dbquerier, exercise_paths, form, field_ids, usernames)
    write_table_to_csv(table, out_filename)


def find_and_export_comments_to_csv(eq: ExtendedQuerier, exercise_paths, out_filename, usernames):


    user_cmt_mtx =find_comments(eq, exercise_paths, usernames)

    export_comments_to_csv(exercise_paths, user_cmt_mtx, out_filename)


def find_and_export_checkboxes_to_csv(eq: ExtendedQuerier, exercise_paths, out_filename, usernames):


    #TODO
    #user_cmt_mtx =find_checkboxes(eq, exercise_paths, usernames)

    #TODO
    #export_checkboxes_to_csv(exercise_paths, user_cmt_mtx, out_filename)

    pass


def export_to_csv(username, formname, field_ids, out_filename):
    """
    Export the given list of fields (in `field_ids`), from labels of forms `formname`
     annotated by `username`. 
    out_filename: .csv filename
    """
    assert False, "TODO: load form from DBQuerier"
    form = load_form(formname)
    fields = select_fields(form, field_ids)

    files = get_labels_with_form(formname, username)

    #html = get_form_as_html(files, fields)

    print("Writing:", out_filename)
    export_form_to_csv(out_filename, files, fields)


def export_form_to_csv(out_filename, label_files, fields):
    table = get_files_as_table(fields, label_files)
    headers = table.headers()
    #print("headers:", headers)


    with open(out_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        csvwriter.writerow(headers)
        for row in table.rows():
            csvwriter.writerow(row)


    pass


def export_radio_option_to_csv(dbquerier : DBQuerier, exercise_paths, formname, field_id, out_filename, usernames):
    #form = load_form(formname)
    form = dbquerier.load_form(formname)

    fields = select_fields(form, [field_id])


    with open(out_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)

        headers = ["exercise"] +[f"data{i}" for i in range(1,len(usernames)+1)] + usernames
        csvwriter.writerow(headers)

        for ex_path in exercise_paths:

            labels = dbquerier.get_users_prx_labels(ex_path, usernames)

            #format
            values = []
            users_row = [0]*len(usernames)
            for j, username in enumerate(usernames):
                if username in labels:
                    users_row[j] = 1
                    prx_labels = labels[username]

                    data_row = dbquerier.get_labels_data_row(prx_labels, username, fields)

                    for i, piece in enumerate(data_row):
                        if piece:
                            values.append(piece)

            values += [0]*(len(usernames) - len(values))

            output_row = [ex_path] + values + users_row
            csvwriter.writerow(output_row)


def export_acc_checkboxes_to_csv(dbquerier : ExtendedQuerier, exercise_paths, formname, out_filename, usernames):

    form = dbquerier.load_form(formname)
    assert form is not None, f"Form {formname} not found."
    field_ids = get_checkboxes_ids(form)
    print(field_ids)
    fields = select_fields(form, field_ids)


    with open(out_filename, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        headers = ["exercise"] +field_ids + usernames
        csvwriter.writerow(headers)
        print(f"Iteration over exercises (N={len(exercise_paths)})")
        for ex_path in exercise_paths:
            print("exercise:", ex_path)
            prx_labels = dbquerier.get_users_prx_labels(ex_path, usernames)
            #users = [usrnm for usrnm in usernames if usrnm in labels]

            #format
            chbx_row, users_row = get_accumulated_checkbox_data(dbquerier, fields, prx_labels, usernames)
            output_row = [ex_path] + chbx_row + users_row
            csvwriter.writerow(output_row)


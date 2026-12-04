#TODO:
# - list tasks.
# - list unlabeled exercises that are queued for review.
# - list unlabeled exercises not queued for review.
#
# Show by pipeline

import csv
import json
import os
import sys
from labeler._version import __version__ as PROGRAM_VERSION
from cltools.utils import add_column_to_csv, load_list, load_column_from_csv
from config import MAIN_DATABASE, Database, split_path
from labeler.report.basics import export_exercise_html
#from labeler.report.exerciselist import export_exercise_html_from_ref, export_exercises_list, show_exc_by_pipeline
#from labeler.report.exporthtml import export_comments_to_html, export_fields_to_html
from labeler.report.exerciselist import ExerciseListExporter
from labeler.report.exportcsv import CSVExporter, export_acc_checkboxes_to_csv, export_radio_option_to_csv, export_stacked_checkboxes_to_csv, export_to_csv, find_and_export_checkboxes_to_csv, find_and_export_comments_to_csv
from labeler.report.exporthtml import HtmlExporter
# from labeler.report.querylabels import find_all_labels_for_user, unlabeled_exercises
from labeler.report.old_elist import show_exc_by_pipeline
from labeler.report.queryext import ExtendedQuerier, UserComment, check_field_ids, find_comments


import argparse

from labeler.report.reformat import exercise_to_text, exercise_to_text_file, exercises_as_table, extract_code_block, table_to_csv
from labeler.report.reformat import format_exercises_to_csv
from labeler.report.reformat import extract_idea
from labeler.report.show import show_all_labels_for_user
from labeler.report.tables import Table
from labeler.resources.digest import ExperimentSetDigest
from labeler.utils.text.basic import escape
from labeler.utils.text.basic import END_LINE
from labeler.utils.utils import un_join


DBQUERIER = ExtendedQuerier(MAIN_DATABASE)

def show_unlabeled_exercises(username, prefix = ""):
    if username is None:
        for  exc in DBQUERIER.unlabeled_exercises(prefix):
            print(exc)
    else:
        raise NotImplementedError("Not implemented for a single user")
        

def show_all_labeled_exercises(prefix = ""):
    for  exc, usernames in DBQUERIER.labeled_exercises(prefix):
        print(exc, usernames)
        

def show_labeled_exercises(username):
    labels = DBQUERIER.find_all_prx_labels_for_user(username)

    for path in labels:
        print(path)



def show_labels_for(exercise_ref, username, formname):
    """
    Show all labels for a given reference, username, and formname.
    """
    
    print("user:", username)
    print("formname:", formname)
    print("path:", exercise_ref)

    labels = DBQUERIER.select_prx_labels_for(exercise_ref, username, formname)
    print(labels)






def add_ideas(input_path, digest_path, output_path):
    
    # load csv
    filenames = load_column_from_csv(input_path, "filename")
    # load digest
    digest = ExperimentSetDigest.load(digest_path)
    # look for "filename" column in csv table
    
    digest_location, _ = os.path.split(digest_path)

    ideas = []
    for reference in filenames:
        _, filename = split_path(reference)
        execreg_filename = digest.get_execreg_for_result(filename)
        if execreg_filename is None:
            idea = ""
        else:
            #TODO: find 
            er_path = os.path.join(digest_location, execreg_filename)
            idea = extract_idea(er_path)
        ideas.append(idea)

       
    # four each row, resolve idea
    # add column
    add_column_to_csv(ideas, "idea", input_path, output_path)



    pass

   

def show_labeled_exercises_with_form(username, formname):
    rel_paths = DBQUERIER.get_labels_with_form(formname, username)

    for path in rel_paths:
        #labels["path"]
        print(path)




def export_condensed_checkboxes(listfile, output, formname, users):

    files = load_list(listfile)
    
    export_acc_checkboxes_to_csv(DBQUERIER, files, formname, output, users)

def export_radio(listfile, output, formname,fieldid, users):

    files = load_list(listfile)
    export_radio_option_to_csv(DBQUERIER, files, formname, fieldid, output, users)

    
def export_checkboxes(listfile, output, formname, users):
    files = load_list(listfile)
    
    #find_and_export_checkboxes_to_csv(DBQUERIER, files, formname, output, users)
    export_stacked_checkboxes_to_csv(DBQUERIER, files, formname, output, users)

def export_comments(listfile, output, users):

    files = load_list(listfile)
    
    find_and_export_comments_to_csv(DBQUERIER, files, output, users)






def read_csv_comments(csv_filename):
    """
     Yields:
        the path of the exercise and a list of UserComment objects for each user.
    """
    with open(csv_filename, "rt") as file_in:
        csvreader = csv.reader(file_in)
        headers = next(csvreader) #skip

        for row in csvreader: 
            path = row[0]
            users = row[1:4]
            comments= row[4:]
            user_cmts = [UserComment(us,cmt) for us, cmt in zip(users,comments)]
            yield path, user_cmts




def comments_csv_to_html(csv_filename, out_filename):

    paths_lst = []
    user_cmt_lst = []
    for path, user_cmt in read_csv_comments(csv_filename):
        paths_lst.append(path)
        user_cmt_lst.append(user_cmt)
    
    he = HtmlExporter(DBQUERIER)
    he.export_comments_to_html(paths_lst, user_cmt_lst, out_filename)
    

def export_comments_html_from_list(filenames, output, users, separate=False):
    """
    Parameters:
        listfile: file with list of exercises (one per line)
        output: output HTML file
        users: list of usernames
    """


    user_cmt_mtx = find_comments(filenames, users)

    he = HtmlExporter(DBQUERIER)
    he.export_comments_to_html(filenames, user_cmt_mtx, output,separate)
 



def export_exercises(file_list, output):

    he = HtmlExporter(DBQUERIER)
    he.export_exercises_list_to_html(file_list, output)


def export_form(formname, output):
    """
    Export the specified form to the output HTML file.

    Parameters:
        formname: name of the form
        output: output HTML file
    """

    he = HtmlExporter(DBQUERIER)
    he.export_form_to_html(formname, output)



def different_fields(fieldid, data : list):
    if len(set(data)) == 1 and len(data) > 1:
        return False
    return True

def different_or_single(fieldid, data : list):
    if not different_fields(fieldid, data):
        return False
    if len(data) == 1:
        return False
    return True


def export_compared_exercises(filename_in, filename_out, usernames, formname, fieldids, filter_mode="", filetype="html", arrange="vertical"):

    files = load_list(filename_in)

    he = HtmlExporter(DBQUERIER)

    filters = {"different" : different_fields, "difforsing":different_or_single}
    filter_func = filters.get(filter_mode, None)
    if filetype == "html":
        he.export_exercises_to_html(files, formname, fieldids, filename_out, usernames, field_filter=filter_func, format=arrange)
    elif filetype == "csv":
        he.export_stacked_fields_to_file(files, formname, fieldids, filename_out, usernames, format="csv")


def export_fields(filenames_in, filename_out, usernames, formname, fieldids, filetype="html"):


    if filetype=="html":
        he = HtmlExporter(DBQUERIER)
        he.export_stacked_fields_to_file(filenames_in, formname, fieldids, filename_out, usernames)
    elif filetype=="csv":
        ce = CSVExporter(DBQUERIER)
        ce.export_stacked_fields_to_file(filenames_in, formname, fieldids, filename_out, usernames)



def search_exercise(eq: ExtendedQuerier, rel_path, terms) -> list:
    exercise = eq.ex_registry.load_resource(rel_path)
    found = []
    for term in terms:
        question = exercise["question"]
        if term in question:
            found.append(term)
    return found

def flag_exercises(filename_in : list, filename_out : str,  terms : list):

    exercises = load_list(filename_in)

    with open(filename_out, "wt") as file_out:
        fieldnames = ["file"] + terms
        writer = csv.DictWriter(file_out, fieldnames)
        writer.writeheader()
        for rel_path in exercises:
            
            found = search_exercise(DBQUERIER, rel_path, terms)
            if len(found) > 0:
                print(rel_path, " -> ", found)
            data = {"file": rel_path}
            for term in terms:
                data[term] = 1 if term in found else 0
            writer.writerow(data)

    pass


def format_plain_text(file_out, input_filenames: list, ex_registy):
    for filename in input_filenames:
        file_out.write(f"==={filename}==="+END_LINE) 
        file_out.write(exercise_to_text(filename,ex_reg=ex_registy))


                #html = export_exercise_html(exercise_data, filename)
                #file_out.write(html + END_LINE)
                #file_out.write("<hr>"+ END_LINE)

def format_exercises(eq: ExtendedQuerier, filename_out : str, input_filenames : list,  format):
    if format == "none":
        if filename_out == "-":
            format_plain_text(sys.stdout, input_filenames, eq.ex_registry)
            print()
        else:
            with open(filename_out, "wt") as file_out:
                format_plain_text(file_out, input_filenames, eq.ex_registry)

                
    elif format == "html":
        with open(filename_out, "wt") as file_out:
            for filename in input_filenames: 
                with open(filename ,"rt") as file_in:
                    exercise_data = json.load(file_in)
                    html = export_exercise_html(exercise_data, filename)
                    file_out.write(html + END_LINE)
                    file_out.write("<hr>"+ END_LINE)
    elif format == "csv":
        format_exercises_to_csv(input_filenames)
        pass
            

def complete_table(eq: ExtendedQuerier, input_filenames: list[str], formname:  str, username : str, filename_out : str):
    """
    Shows:
    - Exercises (as table)
    - ideas
    - labels
    """
    ele = ExerciseListExporter(eq)
    
    print("input paths:")
    for item in input_filenames:
        print("  ", item)
    print("username:", username)
    print("formname:", formname)
    print ("output:", filename_out)

    table = ele.get_compared(input_filenames, formname, username)
    with open(filename_out, "w") as file_out:
        table_to_csv(table, file_out)
   
    



def export_different(filename_input,output, fieldid, formname, usernames):
    """
    Export exercises and comments for differing fields.
    filename_input: input file with exercises
    """
    files = load_list(filename_input)

    he = HtmlExporter(DBQUERIER)
    #TODO
    #he.export_different_fields(files, formname, fieldid, output, usernames)
    he.export_field_differences(files, formname, fieldid, output, usernames)




def export_groups(filename_input,output, fieldid, formname, usernames):
    """
    Export exercises and comments for differing fields.
    filename_input: input file with exercises
    """
    files = load_list(filename_input)

    he = HtmlExporter(DBQUERIER)
    #TODO
    #he.export_different_fields(files, formname, fieldid, output, usernames)
    he.export_field_groups(files, formname, fieldid, output, usernames)



def csv_to_html(filename_in, filename_out):
    #load table from csv
    he = HtmlExporter(DBQUERIER)


    table = Table.from_csv(filename_in)
    new_table = Table(names=table.headers())
    exercise_j = table.headers().index("exercise")
    for row in table.rows():

        ex_path = row[exercise_j]
        row[exercise_j] = he.export_exercise_html_from_ref(ex_path)
        new_table.add_row(row)
    pass
    table_html = new_table.to_html()
    with open(filename_out, "wt") as file_out:
        file_out.write(table_html)

def merge_path_lists(list_filename, paths, relative=False):
    if list_filename:
        filenames = load_list(list_filename)
    else:
        filenames = paths
    if relative:
        filenames = [un_join(MAIN_DATABASE.EXERCISES_PATH, path) for path in filenames]
    return filenames 
    pass

ALL_TASKS = -1

def extract_codeblocks_from_user_tasks(username, count=ALL_TASKS):
    user = DBQUERIER.usrMgr.get_user(username)
    context = DBQUERIER.ctxQrr.get_context(user)
        #context.
    #print("assigned tasks:", len(context.tasks))
    folder = os.path.join("out", username)
    if not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
    start = len(context.done)
    if count == ALL_TASKS:
        tasks = context.tasks
    else:
        tasks = context.tasks[:count]
    for rev_index, task in enumerate(tasks,start):
        content_path = task["path"]
        exercise = DBQUERIER.ex_registry.load_exercise(content_path)
        _,filename = os.path.split(content_path)
        basename, _ = os.path.splitext(filename)
        output_filename = os.path.join(folder, "rev{rev_index:02d}-{basename}.py".format(rev_index=rev_index,basename=basename))
        #See: mcqfactory: cltools.showexercise
        code = extract_code_block(exercise["question"])
        if code is None:
            print("No code found in ", content_path)
        else:
            print("Writing:", output_filename)
            with open(output_filename, "w") as file_out:
                file_out.write(code)

        







def query_cli():

    parser = argparse.ArgumentParser(prog='querycli')
    parser.add_argument("-d", "--database", help="database path", default=None)

    
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    

    #parser_g = subparsers.add_parser('digest', help='digest help')

    parser_f = subparsers.add_parser('fields', help='a help')
    parser_f.add_argument('-u', '--user', help='user help',required=True)
    parser_f.add_argument('-f', '--form', help='form help',required=True)
    parser_f.add_argument('-o', '--out', help='out help')
    parser_f.add_argument('-e', '--exercise', help='exercise help')

    parser_f.add_argument('fieldid', nargs="+")

    parser_l = subparsers.add_parser('labels', help='Show all labels for a given reference, username, and formname.')
    parser_l.add_argument("exercise")
    parser_l.add_argument("-u", "--user")
    parser_l.add_argument("-f", "--form")

    parser_lb = subparsers.add_parser('labeled', help='Show labeled exercises')
    parser_lb.add_argument("-p", "--prefix",default="", help="prefix for relative path (others are skipped)")

    parser_ex = subparsers.add_parser('exercises', help='Find exercises labeled by the given form and users')
    parser_ex.add_argument("formname")
    parser_ex.add_argument("usernames", nargs="+")

    parser_u = subparsers.add_parser('unlabeled', help='Show unlabeled exercises')
    parser_u.add_argument("username", nargs="?")
    parser_u.add_argument("-p", "--prefix",default="", help="prefix for relative path (others are skipped)")

    parser_p = subparsers.add_parser('plines', help='a help')
    parser_p.add_argument("-u", "--user",nargs="?")
    parser_us = subparsers.add_parser('user', help='a help')
    parser_us.add_argument("username")
    parser_lt = subparsers.add_parser('list', help='a help')
    parser_lt.add_argument("listfile")
    parser_lt.add_argument("output")
    parser_lt.add_argument("formname")
    parser_lt.add_argument("usernames",nargs="+")
    parser_lt = subparsers.add_parser('checkboxes', help='export checkboxes to CSV')
    parser_lt.add_argument("listfile", help="file with list of exercises")
    parser_lt.add_argument("output", help="output file (CSV)")
    parser_lt.add_argument("formname", help="form name")
    parser_lt.add_argument("usernames", nargs="+", help="list of usernames")
    parser_cm = subparsers.add_parser('comments', help='export comments to CSV')
    parser_cm.add_argument("listfile", help="file with list of exercises")
    parser_cm.add_argument("output", help="output file (CSV)")
    parser_cm.add_argument("usernames", nargs="+", help="list of usernames")
    parser_rd = subparsers.add_parser('radio', help='a help')
    parser_rd.add_argument("listfile", help="file with list of exercises")
    parser_rd.add_argument("output", help="output file (CSV)")
    parser_rd.add_argument("formname", help="form name")
    parser_rd.add_argument("fieldid", help="field ID")
    parser_rd.add_argument("usernames", nargs="+", help="list of usernames")
    parser_ex = subparsers.add_parser('export', help='export exercises (alone or with comments)')
    parser_ex.add_argument("-l","--list", help="input file with list of exercises")
    parser_ex.add_argument("-f","--form", help="form name")
    parser_ex.add_argument("-s","--separate", help="Output to separated files")
    parser_ex.add_argument("-r","--relative", action="store_true", help="Given references are paths relative to the current directory")
    parser_ex.add_argument("output")
    parser_ex.add_argument("input",nargs="*")
    parser_ex.add_argument("-c", "--comments",nargs="+")


    parser_ch = subparsers.add_parser('csv2html', help='a help')
    parser_ch.add_argument("input")
    parser_ch.add_argument("output")
    parser_fl = subparsers.add_parser('flag', help='a help')
    parser_fl.add_argument("listfile")
    parser_fl.add_argument("output")
    parser_fl.add_argument("terms", nargs="+")
    parser_hc = subparsers.add_parser('htmlcmts', help='a help')
    parser_hc.add_argument("input")
    parser_hc.add_argument("output")
    parser_cp = subparsers.add_parser('complete', help='Export complete table of including idea, exercise elements and labels for the given username')
    parser_cp.add_argument("output")
    parser_cp.add_argument("formname")
    parser_cp.add_argument("username")
    parser_cp.add_argument("-r","--relative", action="store_true", help="Given references are paths relative to the current directory")
    parser_cp.add_argument("-l","--list", help="filename that contains of a list of files")
    parser_cp.add_argument("input",nargs="*")
    parser_ai = subparsers.add_parser('addideas', help='Extract ideas from registers and add to an existing table')
    parser_ai.add_argument("input")
    parser_ai.add_argument("digest")
    parser_ai.add_argument("output")


    parser_ef = subparsers.add_parser('exportflds', help='export fields with stacked users (one line per user)')
    parser_ef.add_argument("output")
    parser_ef.add_argument("formname")
    #parser_ef.add_argument("-o", "--onlydifferent", action="store_true") Is this needed?
    parser_ef.add_argument("-u","--users", nargs="+",required=True)
    parser_ef.add_argument("-f","--fields", nargs="+")
    parser_ef.add_argument("-t","--filetype", default="html", choices=["html","csv"], help="output file type")
    parser_ef.add_argument("-a","--arrange", default="vertical", choices=["vertical","horizontal"], help="arrangement of fields in the HTML output")
    parser_ef.add_argument("-r","--relative", action="store_true", help="Given references are paths relative to the current directory")
    parser_ef.add_argument("-l","--list", help="filename that contains of a list of files")
    parser_ef.add_argument("input",nargs="*")
                           

    parser_cm = subparsers.add_parser('htmlflds', help='a help') #LEGACY
    parser_cm.add_argument("input", help="file with list of tasks")
    parser_cm.add_argument("output", help="output filename")
    parser_cm.add_argument("formname")
    parser_cm.add_argument("-m", "--diffmode", default="")
    parser_cm.add_argument("-u","--users", nargs="+",required=True)
    parser_cm.add_argument("-f","--fields", nargs="+",required=True)
    parser_cm.add_argument("-t","--type",default="html")
    parser_cm.add_argument("-a","--arrange", default="vertical", choices=["vertical","horizontal"], help="arrangement of fields in the HTML output")
    parser_fmt = subparsers.add_parser('reformat', help='a help')
    parser_fmt.add_argument("output")
    parser_fmt.add_argument("input", nargs="*", help="list of exercise references")
    parser_fmt.add_argument("-l", "--list", help="filename with list of exercise references")
    parser_fmt.add_argument("-f","--format",default="none")
    parser_df = subparsers.add_parser('diff', help='show exercises and comments for differring fields')
    parser_df.add_argument("input")
    parser_df.add_argument("output")
    parser_df.add_argument("formname")
    parser_df.add_argument("fieldid")
    parser_df.add_argument("users", nargs=2, help="list of usernames")

    parser_gp = subparsers.add_parser('group', help='show exercises and comments for differring fields')
    parser_gp.add_argument("input")
    parser_gp.add_argument("output")
    parser_gp.add_argument("formname")
    parser_gp.add_argument("fieldid")
    parser_fr = subparsers.add_parser('form', help='show form')
    parser_cb = subparsers.add_parser('codeblocks', help='show program information')
    parser_cb.add_argument("username", help="Username whose tasks will be considered to extract code")
    parser_cb.add_argument("count", type=int, default=ALL_TASKS)


    parser_if = subparsers.add_parser('info', help='show program information')
  


    args = parser.parse_args()

    if args.database:
        database = Database(args.database)
        global DBQUERIER
        DBQUERIER = ExtendedQuerier(database)
        

    #field_ids = ["errors","confusing-ambiguous","missing-element-in-stem", "distractor-valid","already-given", "not-programming","comments"]
    #print(args.fieldid)
    #"out/rolemod1-20241203-131359.csv"
    if args.subcommand == "fields":
        if check_field_ids(args.form, args.fieldid):
            if args.exercise:
                #single exercise
                pass
            elif args.input:
                pass
            else:
                #print("fields:", args.fieldid)
                if args.out:
                    export_to_csv(args.user, args.form, args.fieldid, args.out)
                else:
                    print("No output filename given (use -o).")

        else:
            print("The report was not written.")
    elif args.subcommand == "user":
        show_all_labels_for_user(DBQUERIER, args.username)
    elif args.subcommand == "labels":
        show_labels_for(args.exercise, args.user, args.form)
    elif args.subcommand == "list":
        export_condensed_checkboxes(args.listfile, args.output, args.formname, args.usernames)
    elif args.subcommand == "comments":
        export_comments(args.listfile, args.output,args.usernames)
    elif args.subcommand == "checkboxes":
        export_checkboxes(args.listfile, args.output, args.formname, args.usernames)
    elif args.subcommand == "radio":
        export_radio(args.listfile, args.output,args.formname,args.fieldid,args.usernames)
    elif args.subcommand == "csv2html":
        csv_to_html(args.input, args.output)
    elif args.subcommand == "codeblocks":
        extract_codeblocks_from_user_tasks(args.username, args.count)
    elif args.subcommand == "export":
        filenames = merge_path_lists(args.list, args.input, args.relative)
        if args.comments:
            usernames = args.comments
            export_comments_html_from_list(filenames, args.output,usernames)
        elif len(filenames) > 0:
            #input: txt/csv
            print("input filenames:", len(filenames))
            export_exercises(filenames, args.output)
        elif args.form:
            #export form
            print("Exporting form:", args.form)
            export_form(args.form, args.output)
            pass
    elif args.subcommand == "htmlcmts":
        comments_csv_to_html(args.input, args.output)
    elif args.subcommand == "exportflds":

        filenames = merge_path_lists(args.list, args.input, args.relative)
        print("input filenames:")
        for fname in filenames:
            print("  ", fname)

        export_fields(filenames, args.output, args.users,args.formname, args.fields, args.filetype)
    elif args.subcommand == "htmlflds":
        export_compared_exercises(args.input, args.output, args.users,args.formname, args.fields, args.diffmode,filetype=args.type, arrange=args.arrange)
    elif args.subcommand == "diff":
        export_different(args.input, args.output, args.fieldid,args.formname, args.users)
    elif args.subcommand == "group":
        export_groups(args.input, args.output, args.formname, args.fieldid)
    elif args.subcommand == "unlabeled":
        show_unlabeled_exercises(args.username, args.prefix)
    elif args.subcommand == "labeled":
        show_all_labeled_exercises(args.prefix)

    elif args.subcommand == "reformat":
        files = merge_path_lists(args.list, args.input)
        format_exercises(DBQUERIER, args.output, files, args.format)
    elif args.subcommand == "complete":
        filenames = merge_path_lists(args.list, args.input, args.relative)
        complete_table(DBQUERIER, filenames, args.formname, args.username, args.output)
    elif args.subcommand == "addideas":
        add_ideas(args.input, args.digest, args.output)
        pass
    elif args.subcommand == "flag":
        flag_exercises(args.listfile, args.output, args.terms)

    elif args.subcommand == "plines":
        if args.user:
            pass
        else:
            show_exc_by_pipeline()
    elif args.subcommand == "exercises":
        for username in args.usernames:
            print(f"{username}:")
            show_labeled_exercises_with_form(username, args.formname)

    elif args.subcommand == "info":
        print("Version:", PROGRAM_VERSION)
        #parser.print_help()
        #print("Help")

if __name__ == "__main__":

    query_cli()

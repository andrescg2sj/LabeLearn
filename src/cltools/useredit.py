   
import argparse
import json
import random
import shutil

from cltools.taskmgr import read_distribution
from cltools.utils import load_list
from labeler.report.queryext import ExtendedQuerier
from labeler.resources.digest import ExperimentSetDigest
from config import MAIN_DATABASE, Database, join_path
from labeler.exercises.contentformat import file_contains_exercise
from labeler.platform.taskmanager import TaskManager
from labeler.platform.usermanager import UserManager
from labeler.registry.registry import Registry
import os

from labeler.report.ctxmgr import ContextQuerier
from labeler.utils.utils import un_join

DEFAULT_EX_TYPE = "full-exercise"
DEFAULT_FORM = "round1"


database = MAIN_DATABASE

#aum = AltUserManager()
exercises_registry = Registry(MAIN_DATABASE.EXERCISES_PATH)

def clear_tasks(username):
    ts = TaskManager(database=database)
    ts.op_cleartasks(username)

def remove_head_tasks(username, count):
    ts = TaskManager(database=database)
    result = ts.op_remove_pending_tasks(username,0,count)
    if result != TaskManager.TASK_RESULT_OK:
        print("error code:", result)

def remove_tail_tasks(username, count):
    ts = TaskManager(database=database)
    if count < ts.get_task_num(username):
        print(f"{username} does not have so many tasks.")
    result = ts.op_remove_pending_tasks(username,ts.get_task_num(username)-count,count)
    if result != TaskManager.TASK_RESULT_OK:
        print("error code:", result)


def add_task_list(path, formname, prioritize=False):
    """
    Parameters
    - path to text file that contains a task list (username reference)
    - formname: name of the form used for the tasks
    """
    ts = TaskManager(database=database)

    dist = read_distribution(path)

    for username in dist:
        task_list = dist[username]

            #add_task(username, ref, formname)
        if prioritize:
            task_list.reverse()
        for ref in task_list:
            ts.op_addtask(username, ref, formname, prioritize)


def add_tasks_from_folder(path, username, number=-1):
    """
    number: -1 to select all files, other number to sample 
    """
    raise NotImplementedError("TODO: Setup TaskServer")

    if number == 0:
        return
    
    rel_path = exercises_registry.relative_path(path)
    print("relative folder:", rel_path)

    filenames = list(exercises_registry.listdir(rel_path))
    if number > 0 and number < len(filenames): 
        print(f"selecting sample of {number} elements")
        filenames = random.sample(filenames, number)

    user = aum.get_user(username)
    context = load_context(user)

    cnt_type = DEFAULT_EX_TYPE
    form = DEFAULT_FORM

    for filename in filenames:
        ref = exercises_registry.joinpath(rel_path, filename)
        #add_task(username, ref, DEFAULT_EX_TYPE, DEFAULT_FORM)
        print("adding task:", ref)
        context.add_task(ref, cnt_type, form)
    context.save(user.storage)


def add_tasks(username, paths, formname,prioritize=False):
    ts = TaskManager(database=database)

    if len(paths) == 0:
        print("No paths given.")
        return
    print("Starting...")

    full_list = []
    try:
        for item in paths:
            if Registry.is_pattern(item):
                full_list += exercises_registry.expand_pattern(item)
            else:
                full_list.append(item)
    except Exception as e:
        print("path list:", paths)
        print("Caused error:", str(e))
        return

    print("full list:", len(full_list))

    for path in full_list:
        result = ts.op_addtask(username, path, formname,prioritize=prioritize)
        if result == ts.TASK_RESULT_OK:
            print("Task added: ", path)
        else:
            print(f"Error occurred. Code: {result}. Source: ", path)
        pass
    print("Finished.")



##FIXME: deprecate? different functionalities in one function.
def add_task_advanced(username, path, cnt_type, form, number=0):
    """
    number: If path is a folder, size of subsample (number==0 means 'add all').        
    """
    raise NotImplementedError("TODO: Setup TaskServer")

    user = aum.get_user(username)
    context = load_context(user)
    if exercises_registry.exists(path):
        # add task

        if exercises_registry.isdir(path):

            filenames = list(exercises_registry.listdir(path))
            if number > 0 and number < len(filenames): 
                # TODO
                # randomly select sample
                # add those
                filenames = random.sample(filenames, number)
                pass
            print("adding tasks for files in folder:" + path)
            for filename in filenames:
                print(" - "+filename)
                file_path = exercises_registry.joinpath(path, filename)
                context.add_task(file_path, cnt_type, form)
                context.save(user.storage)


        else:
            print("adding task...")
            context.add_task(path, cnt_type, form)
            context.save(user.storage)
    else:
        print(f"Resource {path} does not exist in user's context.")
    pass


def import_exercise(src_path, username):
    ts = TaskManager(database=database)
    rel_path = ts.op_add_resource(src_path, username)
    print("Exercise stored as:", rel_path)


def import_exercises_to(src_path, username, rel_dst_path):
    """
    Import exercise files from absolute path `src_path` into user's relative path `rel_path`.
    """
    
    exercises_registry = Registry(database.EXERCISES_PATH)
    user_reg = exercises_registry.sub_registry(username)
    dst_path = user_reg.absolute_path(rel_dst_path)
    os.makedirs(dst_path, exist_ok=True)
    for filename in os.listdir(src_path):
        filepath = os.path.join(src_path, filename)
        if file_contains_exercise(filepath):
            shutil.copy(filepath, dst_path)


def import_from_digest(digest_path, username, assign=None,taskform=None, first=False):
    digest = ExperimentSetDigest.load(digest_path)
    digest = digest.without_paths()
    ts = TaskManager(database=database)
    dg_location, dg_filename = os.path.split(digest_path)

    if assign is None:
        assign = username


    for reg in digest.registers:
        exercise_rel_path = reg["result"]
        ex_loc, ex_filename = os.path.split(exercise_rel_path)
        exercise_abs_path = os.path.join(dg_location, ex_filename)
        rel_path = ts.op_add_resource(exercise_abs_path, username, category="result", package_name=digest.package_name)
        print("  rel path:", rel_path)

        if taskform is not None:
            ts.op_addtask(assign, rel_path, taskform, prioritize=first)

        exreg_rel_path = reg["register"]
        _, er_filename = os.path.split(exreg_rel_path)
        exreg_abs_path = os.path.join(dg_location, er_filename)
        ts.op_add_resource(exreg_abs_path, username, category="execution", package_name=digest.package_name)

    pass




def create_user(username):
    um = UserManager(database=database)
    if um.user_exists(username):
        print("User already exists:" + username)
    #TODO: create user
    password = input("Enter user password>")
    #aum.create_user(username, password)

    result = um.create_user(username,password)
    if result:
        um.store_users()

def set_user_email(username, email):
    um = UserManager(database=database)
    if um.set_email(username, email):
        um.store_users()
        print(f"Email {email} set for user {username}.")
    else:
        print(f"User {username} not found.")


def prioritize_last(username, count):
    ts = TaskManager(database=database)
    result = ts.op_move_tasks_to_front(username, count)
    if result != TaskManager.TASK_RESULT_OK:
        print("error code:", result)

def reset_pass(username):
    um = UserManager(database=database)
    new_password = input("Enter new password>")
    user = um.get_user(username)
    um.reset_password(user, new_password)



def remove_done_task(username, index):
    ts = TaskManager(database=database)
    ts.op_remove_done_task(username, index)


def reset_database():
    pass


if __name__ == "__main__":



    parser = argparse.ArgumentParser(prog="useredit")
    parser.add_argument("-d", "--database")
    subparsers = parser.add_subparsers(dest="subcommand", help='subcommand help')
    parser_ct = subparsers.add_parser('cltasks', help='Clear tasks for a given user.')
    parser_ct.add_argument("username")
    parser_a = subparsers.add_parser('addtasks', help='add task for a given user')
    parser_a.add_argument("username")
    parser_a.add_argument("-p", "--paths",nargs="*")
    parser_a.add_argument("-t", "--type", default=DEFAULT_EX_TYPE)
    parser_a.add_argument("-f","--form", default=DEFAULT_FORM)
    parser_a.add_argument("-r","--relative", action="store_true")
    parser_a.add_argument("-k","--keeporder", action="store_true")
    parser_a.add_argument("-l","--list",  help="file containing list of exercises")
    parser_aa = subparsers.add_parser('addtaskadv', help='add task for a given user (advanced mode)')
    parser_aa.add_argument("username")
    parser_aa.add_argument("path")
    parser_aa.add_argument("-t", "--type", default=DEFAULT_EX_TYPE)
    parser_aa.add_argument("-f","--form", default=DEFAULT_FORM)
    parser_aa.add_argument("-s", "--sample", type=int, default=0)
    parser_i = subparsers.add_parser('import', help='a help')
    parser_i.add_argument("username")
    parser_i.add_argument("srcpath")
    parser_i = subparsers.add_parser('importdg', help='Import exercises listed in an ExperimentSetDigest')
    parser_i.add_argument("username", help="User that owns the resources imported")
    parser_i.add_argument("srcpath")
    parser_i.add_argument("-a", "--assign", help="assign tasks to this user. If not specified, owner receives the assignment.")
    parser_i.add_argument("-t", "--task", help="add a task for each imported exercise")
    parser_i.add_argument("-f", "--first", action="store_true")
    parser_c = subparsers.add_parser('create', help='create new user')
    parser_c.add_argument("username")
    parser_rs = subparsers.add_parser('reset', help='reset password for user')
    parser_rs.add_argument("username")
    parser_at = subparsers.add_parser('addtlist', help='Add a list of tasks from a file')
    parser_at.add_argument("path")
    parser_at.add_argument("-t", "--type", default=DEFAULT_EX_TYPE)
    parser_at.add_argument("-f","--form", default=DEFAULT_FORM) 
    parser_at.add_argument("-p","--prioritize", action="store_true") 
    parser_af = subparsers.add_parser('addfolder', help='a help')
    parser_af.add_argument("path")
    parser_af.add_argument("username")
    parser_af.add_argument("-s", "--sample", type=int, default=-1)
    parser_pt = subparsers.add_parser('prioritize', help='Move last N tasks to the beginning of the queue.')
    parser_pt.add_argument("username")
    parser_pt.add_argument("count", type=int)
    parser_rt = subparsers.add_parser('rmtasks', help='Remove tasks for user')
    parser_rt.add_argument("username")
    parser_rt.add_argument("count", type=int)
    parser_rt.add_argument("place",choices=["head", "tail"], help="Where in the queue are tasks taken from.")

    parser_rd = subparsers.add_parser('rmdone', help='remove a done task')
    parser_rd.add_argument("username")
    parser_rd.add_argument("index", type=int)
    parser_rm = subparsers.add_parser('remove', help='a help')
    parser_rm.add_argument("username")
    parser_rm.add_argument("-f", "--first", type=int, default=0)
    parser_rm.add_argument("-l", "--last", type=int, default=0)
    parser_rm = subparsers.add_parser('setemail', help='a help')
    parser_rm.add_argument("username")
    parser_rm.add_argument("email")


    parser_ck = subparsers.add_parser('check', help='Check user database')
    parser_ru = subparsers.add_parser('resetusers', help='Initialize or reset user database')


    args = parser.parse_args()

    database = MAIN_DATABASE
    if args.database is not None:
        database = Database(args.database)


    if args.subcommand == "cltasks":
        clear_tasks(args.username)
    elif args.subcommand == "addtasks":
        #add_task_advanced(args.username, args.path, args.type, args.form, args.sample)
        if args.type != DEFAULT_EX_TYPE:
            print("Warning! Ignoring resource type:", args.type)

        listed_paths = []
        cli_paths = args.paths
        if args.relative:
            cli_paths = [un_join(MAIN_DATABASE.EXERCISES_PATH, path) for path in args.paths]

        if args.list is not None:
            listed_paths = load_list(args.list)

        if args.keeporder:
            cli_paths.reverse()
            listed_paths.reverse()

        paths = listed_paths + cli_paths
        if None in paths:
            raise ValueError("Path list contains None values.")
        
            

        add_tasks(args.username,paths,args.form,args.keeporder)
    elif args.subcommand == "addtlist":
        if args.type != DEFAULT_EX_TYPE:
            print("Warning! Ignoring resource type:", args.type)
        add_task_list(args.path,args.form, args.prioritize)
    elif args.subcommand == "addfolder":
        add_tasks_from_folder(args.path,args.username, args.sample)
    elif args.subcommand == "import":
        import_exercise(args.srcpath, args.username)
    elif args.subcommand == "importdg":
        import_from_digest(args.srcpath, args.username,assign=args.assign, taskform=args.task, first=args.first)
    elif args.subcommand == "create":
        create_user(args.username)
    elif args.subcommand == "reset":
        reset_pass(args.username)
        pass
    elif args.subcommand == "prioritize":
        prioritize_last(args.username, args.count)
    elif args.subcommand == "rmtasks":
        if args.place == "head":
            remove_head_tasks(args.username, args.count)
        elif args.place == "tail":    
            remove_tail_tasks(args.username, args.count)
    elif args.subcommand == "rmdone":
        remove_done_task(args.username, args.count)
        import_from_digest(args.path, args.username)
    elif args.subcommand == "remove":
        if args.first:
            remove_head_tasks(args.username, args.first)
        if args.last:
            remove_tail_tasks(args.username, args.last)
    elif args.subcommand == "addtaskadv":
        print("Warning! Not implemented.")
        #add_task_advanced(args.username, args.path, args.type, args.form, args.sample)
        pass
    elif args.subcommand == "setemail":
        set_user_email(args.username, args.email)
    elif args.subcommand == "check":
        pass

    else:
        parser.print_help()

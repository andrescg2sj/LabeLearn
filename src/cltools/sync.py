import argparse
import os
import shutil

from cltools.synctools.compare import compare_folders, find_unique_elements_in_trees, group_by_first_folder
from cltools.synctools.contextops import search_done_tasks
from config import Database, join_path, MAIN_DATABASE
from labeler.registry.registry import Registry
from labeler.report.queryext import ExtendedQuerier
from labeler.report.querylabels import DBQuerier
from labeler.report.show import show_all_labels_for_user

class DBWriter(ExtendedQuerier):

    def __init__(self, database : Database):
        super().__init__(database)

    def write_labels(self, username, exercise_ref, formname, labels):
        """
        Write labels to the database.
        """
        #labels_path = self.get_abs_labels_path(exercise_ref, username)
        #self.ctxQrr.labels_registry.save_resource(labels_path, labels)
        #self.ctxQrr.add_labels_to_context(username, exercise_ref, labels_path)
        self.ctxQrr.add_labels_to_context(username, exercise_ref, labels)


def show_context(dbquerier: DBQuerier, username):

    user = dbquerier.usrMgr.get_user(username)
    context = dbquerier.ctxQrr.get_context(user)
    print("assigned tasks:", len(context.tasks))
    print("tasks done:", len(context.done))

    pass



def import_labels(database1_path, database2_path, username, ref_list=None):
    dbq1 = ExtendedQuerier(Database(database1_path))
    dbq2 = DBWriter(Database(database2_path))
    labels1 = dbq1.find_all_prx_labels_for_user(username)
    #labels2 = dbq2.find_all_labels_for_user(username)

    #TODO: assert that user is present in both DBs
    user = dbq2.usrMgr.get_user(username)
    context = dbq2.ctxQrr.get_context(user)

    if ref_list:
        for ex in ref_list:
            if ex in labels1:
                print("importing:", ex)
                for label_prx in labels1[ex]:
                    print("prx:", label_prx["labels-path"])
                    labels_data = dbq1.load_labels_for(label_prx["labels-path"], username)
                    #TODO: it seems that the labels are not saved in the context
                    # check add_labels_to_context
                    context.update_labels_task(ex, labels_data)
                    print("tasks done:", len(context.done))

            else:
                print("exercise not found:", ex)

    else:
        
        for ex in labels1:
            print(ex, "->", len(labels1[ex]))
        pass

    
    #FIXME: fix all user storage paths/filenames.
    #storage_path = dbq2.database.from_root(user.storage)
    _, storage_filename = os.path.split(user.storage)
    storage_path = os.path.join(dbq2.database.USERS_FOLDER, storage_filename)

    print("saving context to", storage_path)
    context.save(storage_path)


def compare_exercises(database1_path, database2_path, verbose=False):
    ex_path1 = join_path(database1_path, "exercises")
    ex_path2 = join_path(database2_path, "exercises")
    print("Verbose:", verbose)
    compare_folders(ex_path1, ex_path2, verbose=verbose)
    pass


def copy_labels_for_user(database1_path, database2_path, username):
    #TODO: Check if all forms exists in DB2
    #See 'import_labels'
    dbq1 = DBQuerier(Database(database1_path))
    dbq2 = DBQuerier(Database(database2_path))

    labels1 = dbq1.find_all_prx_labels_for_user(username)
    labels2 = dbq2.find_all_prx_labels_for_user(username)


    #exercises in both labels
    labeled_exercises1 = set(labels1.keys())
    labeled_exercises2 = set(labels2.keys())

    diff = labeled_exercises1.difference(labeled_exercises2)
    user1 = dbq1.usrMgr.get_user(username)
    if user1 is None:
        print("Warning! Could not retrieve user {username} from DB1")
        return
    user2 = dbq2.usrMgr.get_user(username)
    if user2 is None:
        print("Warning! Could not retrieve user {username} from DB2")
        return
    
    context1 = dbq1.ctxQrr.get_context(user1)
    context2 = dbq2.ctxQrr.get_context(user2)

    print("context2 done:", len(context2.done))

    for lbl_exercise in diff:
        #copy exercise file
        if dbq1.ex_registry.exists(lbl_exercise):
            print("exercise already present:", lbl_exercise)
        else:
            if copy_resource(lbl_exercise, dbq1.ex_registry, dbq2.ex_registry):
                print("Copied label:", lbl_exercise)

        label_items = labels1[lbl_exercise]
        #print("labels:",label)

        for item in label_items:
            labels_file = item["labels-path"]
            print("labels:", labels_file)
            if context2.registry.exists(labels_file):
                print("Already exists")
            else:
                print("  ready")

                if copy_resource(labels_file, context1.registry, context2.registry):
                    print("Copied:", labels_file)

            if context2.registry.exists(labels_file):
                # add to context

                i = search_done_tasks(context1, labels_file) 
                if i == -1:
                    print("Could not find task in context1 for exercise:", lbl_exercise)
                    continue

                #TODO: Create an API for this?
                task = context1.done[i]
                j =context2.search_task(lbl_exercise)
                if j > -1:
                    print("Exercise is already reviewed in DB2:", lbl_exercise)
                    #OBS: podría ser revisado con form distinto, lo cual sería válido
                    continue
                print("adding task")
                context2.done.append(task)

    print("context2 done:", len(context2.done))


    # Save context
    #dbq2.usrMgr.save_user_info(user2)
    _, storage_filename = os.path.split(user2.storage)
    storage_path = os.path.join(dbq2.database.USERS_FOLDER, storage_filename)

    print("saving context to", storage_path)
    context2.save(storage_path)





def copy_resource(rel_path, src_registry : Registry, dst_registry : Registry):
    if dst_registry.exists(rel_path):
        print("Warning! file already exists in destination:", rel_path)
        return False
    location, filename = os.path.split(rel_path)
    if not os.path.exists(location):
        dst_loc = dst_registry.absolute_path(location)
        os.makedirs(dst_loc, exist_ok=True)
    dst_path = dst_registry.absolute_path(rel_path)
    shutil.copy(src_registry.absolute_path(rel_path), dst_path)
    return True


def copy_exercises(database1_path, database2_path):
    dbq1 = DBQuerier(Database(database1_path))
    dbq2 = DBQuerier(Database(database2_path))

    exercises_db1 = set(dbq1.ex_registry.walk())
    exercises_db2 = set(dbq2.ex_registry.walk())
    
    diff1_2 = exercises_db1.difference(exercises_db2)
    print("Exercises in DB1 not in DB2:", len(diff1_2))
    print("Exercises in DB2 not in DB1:", len(exercises_db2.difference(exercises_db1)))
    for rel_path in diff1_2:
        if copy_resource(rel_path, dbq1.ex_registry, dbq2.ex_registry):
            print("Copied:", rel_path)




def compare_labels_all_users(dbq1 : DBQuerier,dbq2 : DBQuerier, verbose=False):
    users1 = set(dbq1.usrMgr.users_list())
    users2 = set(dbq2.usrMgr.users_list())
    print("DB1 only users: ", users1.difference(users2))
    print("DB2 only users: ", users2.difference(users1))
    common = users1.intersection(users2)

    exercises_db1 = set(dbq1.ex_registry.walk())
    exercises_db2 = set(dbq2.ex_registry.walk())

    print("Common users: ", common)
    for username in common:
        print("User:", username)
        compare_labels(dbq1,dbq2, username, verbose, exercises_db1, exercises_db2)



def compare_labels(dbq1 : DBQuerier, dbq2 : DBQuerier, username, verbose=False, exercises_db1= None, exercises_db2 = None):

    if exercises_db1 is None:
        exercises_db1 = set(dbq1.ex_registry.walk())
    
    if exercises_db2 is None:
        exercises_db2 = set(dbq2.ex_registry.walk())
    labels1 = dbq1.find_all_prx_labels_for_user(username)
    labels2 = dbq2.find_all_prx_labels_for_user(username)


    #exercises in both labels
    labeled_exercises1 = set(labels1.keys())
    labeled_exercises2 = set(labels2.keys())
    print("labeled exercises 1:", len(labeled_exercises1))
    print("labeled exercises 2:", len(labeled_exercises2))

    user1 = dbq1.usrMgr.get_user(username)
    user2 = dbq2.usrMgr.get_user(username)
    context1 = dbq1.ctxQrr.get_context(user1)
    context2 = dbq2.ctxQrr.get_context(user2)

    different_labels = 0
    #intersection
    if verbose:
        print("== common ==")
    for ex in labeled_exercises1.intersection(labeled_exercises2):
        #prx1 = labels1[ex]
        #prx2 = labels2[ex]
        task_i1 = context1.search_task(ex)
        task_i2 = context2.search_task(ex)
        if task_i1 < 0:
            print("Task not found in DB1 for ex:", ex)
            continue
        if task_i2 < 0:
            print("Task not found in DB2 for ex:", ex)
            continue

        labels1 = context1.get_labels_by_index(task_i1)
        labels2 = context2.get_labels_by_index(task_i2)
        if labels1 != labels2:
            print("  Labels are different for exercise:", ex)
            different_labels += 0
        #if filecmp.cmp()
        if verbose:
            print("  ", ex)
        

    if verbose:
        print("== DB1 only ==")
        for ex in labeled_exercises1.difference(labeled_exercises2):
            print("  ", ex)

    if verbose:
        print("== DB2 only ==")
        for ex in labeled_exercises2.difference(labeled_exercises1):
            print("  ", ex)
    print("== Summary ==")
    print(f"common labeled exercise files: {len(labeled_exercises1.intersection(labeled_exercises2))}")
    print("Different labels:", different_labels)
    print(f"Labeled exercises only in 1: {len(labeled_exercises1.difference(labeled_exercises2))} files")
    print(f"Labeled exercises only in 2: {len(labeled_exercises2.difference(labeled_exercises1))} files")
    print(f"Labeled exercises in 1 not in DB2: {len(labeled_exercises1.difference(exercises_db2))} files")
    print(f"Labeled exercises in 2 not in DB1: {len(labeled_exercises2.difference(exercises_db1))} files")


    # others?

def check_user(dbq : DBQuerier, username: str):
        if not dbq.usrMgr.user_exists(username):
            print(f"There is no user {username} un the database")
            return False
        user = dbq.usrMgr.get_user(username)
        try:
            context = dbq.ctxQrr.get_context(user)
        except FileNotFoundError as e:
            print("User data file not found for user:", username)
            print(str(e))
            return False

        if context is None:
            print(f"Could not load context for user {username}")
            return False
        missing_labels = 0
        missing_exercises = 0
        no_labels = 0
        print(f"{context.count_done()} done tasks")

        user_labels_reg = dbq.ctxQrr.labels_registry.sub_registry(username)
        for task in context.done:
            if "labels-path" in task:
                rel_path = task["labels-path"]
                if not user_labels_reg.exists(rel_path):
                    missing_labels += 1
                    print("Labels file not found:",rel_path)
                if "path" in task:
                    if not dbq.ex_registry.exists(task["path"]):
                        print("Exercise not found: ", task["path"])
                        missing_exercises +=1
                else:
                    print(f"Task does not point to an exercise (Labels file: {rel_path})")
                    missing_exercises +=1
                #labels = context.get_labels(task)

            elif not "content" in task:
                print("No labels:", task)
                no_labels += 1
                
        
        if missing_labels > 0 or no_labels > 0 or missing_exercises > 0:
            print(f"Missing labels data: {missing_labels}")
            print(f"Missing exercises: {missing_exercises}")
            print(f"Done tasks without labels file: {no_labels}")
            return False
        print(f"Data is consistent for user {username}")
        return True
        

def check_all_users(dbq : DBQuerier):
    inconsistent_users = 0
    for username in dbq.usrMgr.users_list():
        if not check_user(dbq, username):
            inconsistent_users += 1
    print(f"{inconsistent_users} users have inconsistent data.")


def compare_labels_for_exercise(database1_path, database2_path, username):

    dbq1 = DBQuerier(Database(database1_path))
    dbq2 = DBQuerier(Database(database2_path))
    labels1 = dbquerier.find_all_prx_labels_for_user(username)
    labels2 = dbquerier.find_all_prx_labels_for_user(username)


    #labels = dbquerier.select_prx_labels_for(exercise_ref, username, formname)



    #for exc_path in labels:
    #    print(exc_path," -> ", labels[exc_path])
    #pass




def show_labels_for_exercise(db_root, exercise_ref, username, formname):
    
    print("user:", username)
    print("formname:", formname)
    print("path:", exercise_ref)

    dbquerier = ExtendedQuerier(db_root)
    labels = dbquerier.select_prx_labels_for(exercise_ref, username, formname)
    print(labels)



def compare_forms(dbq1 : DBQuerier, dbq2 : DBQuerier):
    forms1 = set(dbq1.formmgr.forms.keys())
    forms2 = set(dbq2.formmgr.forms.keys())

    print("Forms in DB1:", forms1)
    print("Forms in DB2:", forms2)

    print("Forms in DB1 not in DB2:", forms1.difference(forms2))
    print("Forms in DB2 not in DB1:", forms2.difference(forms1))

def copy_forms(database1_path, database2_path):
    dbq1 = DBQuerier(Database(database1_path))
    dbq2 = DBQuerier(Database(database2_path))

    forms1 = set(dbq1.formmgr.forms.keys())
    forms2 = set(dbq2.formmgr.forms.keys())

    diff1_2 = forms1.difference(forms2)
    print("Forms in DB1 not in DB2:", len(diff1_2))
    for formname in diff1_2:
        form_path = dbq1.formmgr.get_form_path(formname)
        dst_path = dbq2.formmgr.get_form_path(formname)
        shutil.copy(form_path, dst_path)
        print("Copied form:", formname)
        #print("  from:", form_path)
        #print("  to:", dst_path)


if __name__ == "__main__":


    parser = argparse.ArgumentParser(prog='sync')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")

    #parser_g = subparsers.add_parser('digest', help='digest help')

    parser_f = subparsers.add_parser('labels', help='show labels in a given database')
    parser_f.add_argument('database', help='database path')
    parser_f.add_argument("exercise")
    parser_f.add_argument("-u", "--user")
    parser_f.add_argument("-f", "--form")
    parser_u = subparsers.add_parser('user', help='show labels for a given user')
    parser_u.add_argument('database', help='database path')
    parser_u.add_argument("username")

    
    #parser_f.add_argument('-f', '--form', help='form help',required=True)
    #parser_f.add_argument('-o', '--out', help='out help')
    #parser_f.add_argument('-e', '--exercise', help='exercise help')

    #parser_f.add_argument('fieldid', nargs="+")
    parser_cp = subparsers.add_parser('cmplabels', help='compare labels from two different databases')
    parser_cp.add_argument('database1', help='database path')
    parser_cp.add_argument('database2', help='database path')
    parser_cp.add_argument("-a","--all", action="store_true", help="Compare for all users")
    parser_cp.add_argument("usernames", nargs="*", help="list of usernames to compare")
    parser_cp.add_argument("-v","--verbose", action="store_true")
    parser_dn = subparsers.add_parser('context', help='show username contex')
    parser_dn.add_argument('database', help='database path')
    parser_dn.add_argument("username")
    parser_cp = subparsers.add_parser('import', help='import labels from one database to another for a given user')
    parser_cp.add_argument('database1', help='database path')
    parser_cp.add_argument('database2', help='database path')
    parser_cp.add_argument("username")
    parser_cp.add_argument("-l", "--list", help='list of exercises to import', nargs="+")
    parser_ex = subparsers.add_parser('exercises', help='Compare exercises from two different databases')
    parser_ex.add_argument('database1', help='database path')
    parser_ex.add_argument('database2', help='database path')
    parser_ex.add_argument('-v', '--verbose', action="store_true")
    parser_fu = subparsers.add_parser('findunique', help='Compare multiple folders')
    parser_fu.add_argument('paths', nargs="+")
    parser_fu.add_argument('-g', '--group', action="store_true")
    parser_fu.add_argument('-v', '--verbose', action="store_true")
    parser_cu = subparsers.add_parser('checkusers', help='Check user data consistency')
    parser_cu.add_argument('-s', '--single', help="Check only one user")
    parser_cu.add_argument('-d', '--database')
    parser_cpe = subparsers.add_parser('cpexercises', help='Copy exercises files')
    parser_cpe.add_argument('database1', help='database path')
    parser_cpe.add_argument('database2', help='database path')
    parser_cpl = subparsers.add_parser('copylabels', help='Copy label exercises (and context)')
    parser_cpl.add_argument('database1', help='database path')
    parser_cpl.add_argument('database2', help='database path')
    parser_cpl.add_argument("username")
    parser_cf = subparsers.add_parser('cmpforms', help='compare forms from two different databases')
    parser_cf.add_argument('database1', help='database path')
    parser_cf.add_argument('database2', help='database path')
    parser_cpf = subparsers.add_parser('copyforms', help='copy forms from one database to another')
    parser_cpf.add_argument('database1', help='database path')
    parser_cpf.add_argument('database2', help='database path')


    args = parser.parse_args()

    if args.subcommand == "labels":
        show_labels_for_exercise(args.database, args.exercise, args.user, args.form)
        pass
    elif args.subcommand == "user":
        database = Database(args.database)
        dbquerier = DBQuerier(database)
        show_all_labels_for_user(dbquerier, args.username)
    elif args.subcommand == "context":
        database = Database(args.database)
        dbquerier = DBQuerier(database)
        show_context(dbquerier, args.username)
    elif args.subcommand == "cmpforms":
        dbq1 = DBQuerier(Database(args.database1))
        dbq2 = DBQuerier(Database(args.database2))
        compare_forms(dbq1, dbq2)

    elif args.subcommand == "cmplabels":
        dbq1 = DBQuerier(Database(args.database1))
        dbq2 = DBQuerier(Database(args.database2))
        if args.all:
                compare_labels_all_users(dbq1, dbq2, args.verbose)
        else:
            for username in args.usernames:
                compare_labels(dbq1, dbq2, username, args.verbose)
    elif args.subcommand == "import":
        import_labels(args.database1, args.database2, args.username, args.list)
    elif args.subcommand == "exercises":
        compare_exercises(args.database1, args.database2,args.verbose)
    elif args.subcommand == "cpexercises":
        copy_exercises(args.database1, args.database2)
    elif args.subcommand == "copylabels":
        copy_labels_for_user(args.database1, args.database2, args.username)
    elif args.subcommand == "copyforms":
        copy_forms(args.database1, args.database2)
    elif args.subcommand == "findunique":
        unique = find_unique_elements_in_trees(args.paths)
        for key in unique:
            print(key, len(unique[key]))
            if args.group:
                groups = group_by_first_folder(unique[key])
                for key in groups:
                    print("  ", key, ":", len(groups[key]))
                    if args.verbose:
                        for item in groups[key]:
                            print("    ", item)
    elif args.subcommand == "checkusers":
        database = MAIN_DATABASE
        if args.database is not None:
            database = Database(args.database)

        if args.single is not None:
            check_user(DBQuerier(database), args.single)
        else:
            check_all_users(DBQuerier(database))

    pass
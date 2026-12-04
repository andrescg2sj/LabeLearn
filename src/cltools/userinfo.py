import sys

import argparse

from config import MAIN_DATABASE, Database
from labeler.platform.usermanager import UserManager
from labeler.registry.registry import Registry
from labeler.report.ctxmgr import ContextQuerier
from labeler.report.queryext import ExtendedQuerier

import logging

database = None
DBQUERIER = None

#um = UserManager()
#cm = ContextQuerier()

def show_user(username):
    user = DBQUERIER.usrMgr.get_user(username)
    try:
        context = DBQUERIER.ctxQrr.get_context(user)
        print("user data path:", user.storage)
        print("assigned tasks:", len(context.tasks))
        print("done tasks:", len(context.done))
        print("email:", user.email)
    except FileNotFoundError as e:
        print(f"ERROR: User data not found for {username}")


def show_tasks(username):
    user = DBQUERIER.usrMgr.get_user(username)
    context = DBQUERIER.ctxQrr.get_context(user)
    for t in context.tasks:
        if "form" in t:
            print(t["path"], " form:", t["form"])
        else:
            print(t["path"], " form: ?")



def show_labels(username):
    labels_registry = DBQUERIER.ctxQrr.labels_registry
    user_registry = labels_registry.sub_registry(username)
    for filename in user_registry.walk():
        data = user_registry.load_resource(filename)
        if "metadata" in data:
            if "src-path" in data["metadata"]:
                print(filename, " -> (src)", data["metadata"]["src-path"])
            else:
                print(filename, " -> (metadata)", data["metadata"].keys())
        else:
            print(filename, " -> ?")
        

def list_users():
    for user in DBQUERIER.usrMgr.users_list():
        print(user)

if __name__ == "__main__":
    
    parser = argparse.ArgumentParser(prog="accountmrg")
    parser.add_argument("-d", "--database")
    subparsers = parser.add_subparsers(dest="subcommand", help='subcommand help')
    parser_ls = subparsers.add_parser('list', help='list help')
    parser_c = subparsers.add_parser('show', help='Show general user info')
    parser_c.add_argument("username")
    parser_t = subparsers.add_parser('tasks', help='Show all tasks')
    parser_t.add_argument("username")
    parser_l = subparsers.add_parser('labels', help='a help')
    parser_l.add_argument("username")


    args = parser.parse_args()

    logger = logging.getLogger("Main")
    logger.setLevel(logging.DEBUG)
    logging.basicConfig(level=logging.DEBUG)
    #logger.info("Hello")
    rlog = logging.getLogger("root")
    #print("root:", rlog.level)
    #print("levels:", logging.DEBUG, logging.INFO, logging.WARNING)

    database = MAIN_DATABASE
    if args.database is not None:
        database = Database(args.database)
    DBQUERIER = ExtendedQuerier(database)

    if args.subcommand == "show":
        show_user(args.username)
    elif args.subcommand == "tasks":
        show_tasks(args.username)
    elif args.subcommand == "labels":
        show_labels(args.username)
    elif args.subcommand == "list":
        list_users()
    else:
        parser.print_help()

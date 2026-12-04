
import argparse
import json
import os
import sys

from labeler.platform.labels import ContextFactory
from labeler.registry.registry import Registry


from labeler.versions.ctasks import update_format_tasks
from labeler.versions.clabels import load_user_info_v0_1_1, update_done_tasks

def update_tasks(old_filename, new_filename, labels_reg_path, username, form = None):
    """
    
    """

    old_context = load_user_info_v0_1_1(old_filename)
    
    #registry = Registry(MAIN_DATABASE.EXERCISES_PATH)

    labels_registry = Registry(labels_reg_path)
    cfactory = ContextFactory(labels_registry)
    new_context = cfactory.create(username)


    old_tasks = old_context.tasks
    update_format_tasks(old_tasks, new_context,form)

    update_done_tasks(old_context, new_context)
    
    print("writing:", new_filename)
    new_context.save(new_filename)


if __name__ == "__main__":
        
    parser = argparse.ArgumentParser(prog='convert')
    #subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    #parser_t = subparsers.add_parser('tasks', help='pack help')
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("-f","--form")
    parser.add_argument("-u","--user")

    args = parser.parse_args()
    if not os.path.isdir(args.dst): 
        print("Expected: folder path (found: %s)"% args.dst)
        sys.exit(-1)

    path, filename = os.path.split(args.src)
    dst_filename = os.path.join(args.dst, filename)
    dst_labels= os.path.join(args.dst, "labels")

    if args.user:
        username = args.user
    else:
        username = filename[:-len(".json")] 

    print("username:",username)
    if args.form:
        print("form:",args.form)
        update_tasks(args.src, dst_filename,dst_labels, username, args.form)
    else:
        print("no form")
        update_tasks(args.src, dst_filename,dst_labels, username)

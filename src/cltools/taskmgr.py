
import argparse
import os

from labeler.platform.tasks import distribute, distribute_uniform
import random

END_LINE = '\n'


def show_distribution(path, usernames : list, redundancy:int=2, interpolate:bool=False,shuffle:bool = False, uniform:bool=True):
    """
    Docstring for show_distribution
    
    :param path: path to folder or list of references
    :param usernames: Description
    :type usernames: list
    :param redundancy: Description
    :type redundancy: int
    :param interpolate: Description
    :type interpolate: bool
    """
    if os.path.isdir(path):
        filenames = [filename for filename in os.listdir(path) if filename.endswith(".json")]
    else:
        with open(path, "rt") as file_in:
            filenames = [line.strip() for line in file_in if line.strip() != ""]
    if uniform:
        dist = distribute_uniform(filenames,usernames,redundancy=redundancy,interpolate=interpolate, shuffle=shuffle)
    else:
        dist = distribute(filenames,usernames,redundancy=redundancy,interpolate=interpolate, shuffle=shuffle)
    check_distribution(dist)
    return dist
    

def test_distribution(tasks : list, usernames : list, redundancy: int,  inter: bool):
    dist = distribute(tasks,usernames,redundancy=redundancy,interpolate=inter)
    for user in usernames:
        print(user, dist[user])

    print("check:")
    check_distribution(dist)
    return dist

    
def check_distribution(dist: dict):
    elems = {}
    for user in dist:
        for e in dist[user]:
            users = elems.get(e,[])
            users.append(user)
            elems[e] = users
    
    print("redundancy:")
    redundancies = []
    for e in elems:
        redundancy = len(elems[e]) 
        redundancies.append(redundancy)
        print(e, redundancy)
    print("min:", min(redundancies))
    for username in dist:
        print(username, len(dist[username]))
    print("Overlap:")
    usernames = list(dist.keys())
    print(usernames)

    matrix = []
    for i in range(len(usernames)):
        matrix.append([])
        set_i = set(dist[usernames[i]]) 
        for j in range(len(usernames)):
            set_j = set(dist[usernames[j]]) 
            common = set_i.intersection(set_j)
            matrix[i].append(len(common))
        print(matrix[i])




def write_distribution(dist, filename):
    print("Writing",filename)    
    with open(filename, "wt") as file_out:
        for username in dist:
            print(username, f": {len(dist[username])} tasks")
            for task in dist[username]:
                file_out.write(f"{username} {task} {END_LINE}")

def read_distribution(filename):
    dist = {}
    with open(filename, "rt") as file_in:
        for line in file_in:
            username, reference = line.strip().split()
            items = dist.get(username, [])
            items.append(reference)
            dist[username] = items
    return dist


    

if __name__ == "__main__":

    
    parser = argparse.ArgumentParser(prog="taskmgr")
    subparsers = parser.add_subparsers(dest="subcommand", help='subcommand help')
    parser_d = subparsers.add_parser('distribute', help='list help')
    parser_d.add_argument("path")
    parser_d.add_argument("username",nargs="+")
    parser_d.add_argument("-i","--interpolate",action="store_true")
    parser_d.add_argument("-s","--shuffle",action="store_true")
    parser_d.add_argument("-u","--uniform",action="store_true")
    parser_d.add_argument("-r","--redundancy",type=int,default=2)
    parser_d.add_argument("-o","--output")

    parser_t = subparsers.add_parser('test', help='list help')
    parser_t.add_argument("-t","--tasks",type=int)
    parser_t.add_argument("-u","--users", nargs="+")
    parser_t.add_argument("-i","--interpolate",action="store_true")
    parser_t.add_argument("-r","--redundancy",type=int,default=2)
    parser_t.add_argument("-s","--sample",type=int)
    parser_t.add_argument("-o","--output")

    parser_c = subparsers.add_parser('check', help='list help')
    parser_c.add_argument("path")

    args = parser.parse_args()

    if args.subcommand == "distribute":
        dist = show_distribution(args.path, args.username, redundancy=args.redundancy, interpolate=args.interpolate,shuffle=args.shuffle, uniform=args.uniform)
        if args.output:
            write_distribution(dist, args.output)

    elif args.subcommand == "test":
        tasks = list(range(args.tasks))
        if args.sample:
            random.shuffle(tasks)
            tasks = tasks[:args.sample]
        dist = test_distribution(tasks, args.users,args.redundancy, args.interpolate)
        if args.output:
            write_distribution(dist, args.output)
    elif args.subcommand == "check":
        dist = read_distribution(args.path)
        check_distribution(dist)
    else:
        parser.print_help()

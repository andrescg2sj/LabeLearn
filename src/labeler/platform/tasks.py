import itertools
from math import ceil, floor
import random

#https://stackoverflow.com/questions/312443/how-do-i-split-a-list-into-equally-sized-chunks
# (modified)
def chunks(lst, num):
    """Divides lst in num parts.
    If lst size is not divisible by num, the first chunk is extended.
    """
    size = floor(len(lst)/num)
    first = size + (len(lst)%num)
    yield lst[0:first]
    for i in range(first, len(lst), size):
        yield lst[i:i+size]

def sublists(parts, indices):
    #container = []
    #for i in indices:
    #    container.append(parts[i])
    #return container
    return [parts[i] for i in indices] 

def aggregate(sublists):
    assigned = []
    for part in sublists:
        assigned += part
    return assigned

def combine(sublists):
    copies = [s.copy() for s in sublists]
    count_elements = sum([len(x) for x in sublists])
    assigned = []
    j = 0
    while sum([len(s) for s in copies]) > 0:
    #for i in range(count_elements):
        
        if len(copies[j]) > 0:
            assigned.append(copies[j].pop(0))
        j = (j+1)%len(copies)
    return assigned

def distribute(tasks, users, redundancy=2,interpolate=False, shuffle=False):
    """
    interpolate: 
        When False, it produces a simpler distribution: sublists are followed sequentially.
        When True, it favours that even when the users don't complete all tasks, the redundancy is preserved as much as possible.
    """

    if shuffle:
        random.shuffle(tasks)

    assignments = dict()

    num_users = len(users)

    if redundancy >= num_users:
        redundancy = num_users
        for user in users:
            assignments[user] = tasks
        return assignments

    # define N blocks
    parts = list(chunks(tasks, num_users))
    print("parts:", parts)
    #parts_copy = list(parts)
    #print(x)
    # combinations C(N, redundancy)
    # i.e. all subsets of parts 
    full = list(range(num_users))
    for i, user  in enumerate(users):
        #indices = list(map(lambda x:x%N, range(i,i+redundancy)))
        #subs = sublists(parts,indices)
        if i+redundancy <= num_users:
            subs = parts[i:i+redundancy]
        else:
            subs = parts[i:]+parts[:(i+redundancy)%num_users]

        #print(indices)
        if interpolate:
            assigned = combine(subs)
        else:
            assigned = aggregate(subs)

        assignments[user] = assigned

    return assignments


def all_str(items):
    for item in items:
        if type(item) != str:
            return False
    return True


def distribute_uniform(tasks, users, redundancy=2,interpolate=False, shuffle=False):
    """
    interpolate: 
        When False, it produces a simpler distribution: sublists are followed sequentially.
        When True, it favours that even when the users don't complete all tasks, the redundancy is preserved as much as possible.
    """

    if shuffle:
        random.shuffle(tasks)

    assignments = dict()

    num_users = len(users)

    if redundancy >= num_users:
        redundancy = num_users
        for user in users:
            assignments[user] = tasks
        return assignments
    


    # define N blocks
    #parts = list(chunks(tasks, num_users))
    #print("parts:", parts)

    tasks_per_user = (len(tasks) // len(users))* redundancy
    
    for user in users:
        assignments[user] = []

    for i, user  in enumerate(users):

        rest = users[i+1:]
        given = len(assignments[user])

        count  = max(tasks_per_user - given,0)
        to_be_assigned = tasks[:count]
        tasks = tasks[count:]

        assignments[user] += to_be_assigned
        if not all_str(assignments[user]):
            raise AssertionError(f"i={i} user={user}")

        if len(rest) > 0 and len(to_be_assigned) > 0:
            parts = list(chunks(to_be_assigned, len(rest)))
            for other_user, part in zip(rest, parts):

                assignments[other_user] += part
                if not all_str(assignments[other_user]):
                    raise AssertionError(f"i={i}, other_user={other_user}")

    for user in users:
        print(user)
        for item in assignments[user]:
            print("  ", item)

    return assignments


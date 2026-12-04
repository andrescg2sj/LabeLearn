"""
Comprobaciones convenientes:

¿Hay ficheros iguales entre sí dentro de alguno de los dos árboles?
"""
import json
import sys
import os
from datetime import datetime
from pathlib import Path

EXCERPT_LENGTH = 20

EXCERPT_STEP = 100

def excerpt(text):
    return text[::EXCERPT_STEP]
    #return text[:EXCERPT_LENGTH]



def excerpt_from_file(path):
    with open(path, "rt") as file_in:
        data = file_in.read()
        return excerpt(data)
    

def catalog(folder, traces : dict):
    """
    This function looks recursively for files in a folder and
    creates populates the dictionary 'traces' associating an "excerpt" 
    to each file inside the tree.
    """
    for filename in os.listdir(folder):
        path = os.path.join(folder, filename)
        if os.path.isdir(path):
            catalog(path, traces)
        else:
            key = excerpt_from_file(path)
            items = traces.get(key, [])
            items.append(path)
            traces[key] = items


def compare_folder_list(folders):
    """
    Compare a list of folders. Check internal paths only (not contents).
    Show which elements are unique to each folder.
    """
    #TODO

def compare_folders(folder1, folder2, store=False, verbose=False):

    traces1 = {}
    traces2 = {}

    catalog(folder1, traces1)    
    catalog(folder2, traces2)    

    # TODO: extract
    keys = set(traces1.keys()).union(set(traces2.keys()))

    common = []
    folder1_only = []
    folder2_only = []
    for key in keys:
        if key in traces1 and key in traces2:
            common.append({"folder1": traces1[key], "folder2": traces2[key]})
        elif key in traces1:
            folder1_only.append(traces1[key])
        elif key in traces2:
            folder2_only.append(traces2[key])
    


    if store:
        now = datetime.now()
        filename = now.strftime("%Y%m%d") + "-common.json" 
        with open(filename, "wt") as file_out:
            json.dump(common, file_out)

    if verbose:
        print("=== common ===")
        for reg in common:
            print("  ", reg)
        print(f"== folder 1 only ==")
        for items in folder1_only:
            for file in items:
                print(file)

        print("== folder 2 only ==")
        for items in folder2_only:
            for file in items:
                print(file)
    print("=== summary ===")
    print("common:", len(common))
    print("folder1 only:", len(folder1_only))
    print("folder2 only:", len(folder2_only))
    print("Longest key:", len(max(keys,key=len)))




def compare_file_trees(path1, path2):
    """
    Compare two directory trees and print:
      - Number of common elements
      - Elements unique to each tree

    Args:
        path1 (str or Path): Path to the first directory tree
        path2 (str or Path): Path to the second directory tree
    """
    path1 = Path(path1)
    path2 = Path(path2)

    if not path1.exists() or not path2.exists():
        raise FileNotFoundError("One or both paths do not exist.")

    if not path1.is_dir() or not path2.is_dir():
        raise NotADirectoryError("Both paths must be directories.")

    # Get all relative paths (files + folders) for each tree
    def get_all_elements(root):
        elements = set()
        for dirpath, dirnames, filenames in os.walk(root):
            rel_dir = Path(dirpath).relative_to(root)
            elements.add(rel_dir)  # include directories
            for name in filenames:
                elements.add(rel_dir / name)
        return elements

    elements1 = get_all_elements(path1)
    elements2 = get_all_elements(path2)

    # Compare sets
    common = elements1 & elements2
    unique1 = elements1 - elements2
    unique2 = elements2 - elements1

    # Print summary
    print(f"📁 Comparing '{path1}' and '{path2}'")
    print(f"Common elements: {len(common)}")
    print(f"Unique to {path1.name}: {len(unique1)}")
    print(f"Unique to {path2.name}: {len(unique2)}\n")

    if unique1:
        print(f"🟢 Unique to {path1.name}:")
        for item in sorted(unique1):
            print("  ", item)
    if unique2:
        print(f"\n🔵 Unique to {path2.name}:")
        for item in sorted(unique2):
            print("  ", item)

    return {
        "common_count": len(common),
        "unique_to_first": unique1,
        "unique_to_second": unique2,
    }



def find_unique_elements_in_trees(paths):
    """
    Given a list of directory paths, return a dictionary where:
      - each key is a path,
      - the value is a list of relative paths that are unique to that directory.

    Args:
        paths (list[str | Path]): List of directory paths.

    Returns:
        dict[str, list[str]]: A dictionary mapping each path to its unique relative elements.
    """
    # Convert all paths to Path objects and check validity
    path_objs = [Path(p) for p in paths]
    for p in path_objs:
        if not p.exists():
            raise FileNotFoundError(f"Path does not exist: {p}")
        if not p.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {p}")

    # Helper: collect all relative elements (files + dirs)
    def collect_elements(root):
        elements = set()
        for dirpath, dirnames, filenames in os.walk(root):
            rel_dir = Path(dirpath).relative_to(root)
            elements.add(rel_dir)
            for name in filenames:
                elements.add(rel_dir / name)
        return elements

    # Build a mapping from path → set of elements
    tree_elements = {str(p): collect_elements(p) for p in path_objs}

    # Compute union of all elements
    all_elements = set().union(*tree_elements.values())

    # Find unique elements for each path
    unique_dict = {}
    for path, elements in tree_elements.items():
        # Elements that appear only in this tree
        others = all_elements - elements
        # An element is unique if it's not found in any other set
        unique_items = [
            e for e in elements if all(e not in other for k, other in tree_elements.items() if k != path)
        ]
        unique_dict[path] = sorted(map(str, unique_items))

    return unique_dict


from pathlib import Path
from collections import defaultdict

def group_by_first_folder(paths):
    """
    Group a list of relative paths by their first folder name.

    Args:
        paths (list[str | Path]): List of relative file or directory paths.

    Returns:
        dict[str, list[str]]: A dictionary mapping the first folder name to the list of paths.
                              If a path has no folder (e.g., 'file.txt'), it's grouped under '' (empty string).
    """
    grouped = defaultdict(list)

    for p in paths:
        p = Path(p)
        # Get first folder, or empty string if the path has no parent
        first_folder = p.parts[0] if len(p.parts) > 1 else ''
        grouped[first_folder].append(str(p))

    return dict(grouped)




if __name__ == "__main__":
    path1 = sys.argv[1]
    path2 = sys.argv[2]
    compare_folders(path1, path2)


    pass
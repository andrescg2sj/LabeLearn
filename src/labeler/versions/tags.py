import csv
from labeler.exercises.old import search_exercise
from labeler.registry.registry import Registry


def create_conversion_table():
    registry = Registry("data/exercises")
    table = []
    for i in range(664):
        path = search_exercise(str(i), registry)
        if path in table:
            print("Warning! path already present:", path)
        if path != None and not str(i) in path:
            print(f"Warning! file does not seem to match id {id}. File: {path}")
        
        table.append(path)
    return table
        
        


def convert_tags(old_tags_csv, new_tags_csv):
    """
    From version 0.1.x? (exercises by ID) to 0.2.x (execises by path) 
    """
    table = create_conversion_table()
    with open(new_tags_csv, "wt") as file_out:
        csvwriter = csv.writer(file_out)
        with open(old_tags_csv, "rt") as file_in:
            #self.default_tags = json.load(file_in)
            csvreader = csv.reader(file_in)
            for row in csvreader:
                ex_id = row[0]
                tags = row[1]
                #self.default_tags[ex_id] = tags
                num_id = int(ex_id)

                path = table[num_id]
                csvwriter.writerow([path, tags]) 


if __name__ == "__main__":
    convert_tags("data/defaulttags.csv","data/defaulttags-0.2.csv")
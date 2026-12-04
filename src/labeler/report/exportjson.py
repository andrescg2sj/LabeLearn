



from labeler.report.exerciselist import ExerciseListExporter
from labeler.report.reformat import table_to_csv
from labeler.report.queryext import ExtendedQuerier
from labeler.report.tables import Table

def table_to_json(table: Table):
    #csvwriter = csv.writer(file_out)
    headers = table.headers()
    table = {"headers": headers, "data" : []}
    #csvwriter.writerow(headers)
    for row in table.rows():
        table["data"].append(dict(zip(headers, row)))
    return table



class JSONExporter(ExerciseListExporter):

    def __init__(self, eq : ExtendedQuerier):
        super().__init__(eq)



    def export_stacked_fields(self, ex_path_lst, formname, field_ids :list, usernames : list):
        table = self.get_stacked_fields(ex_path_lst, formname, field_ids, usernames)
        return table_to_json(table)

    




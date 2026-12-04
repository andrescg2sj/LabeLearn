import os
from labeler.report.old_elist import exercises_by_pipeline
from labeler.report.queryext import ExtendedQuerier
from labeler.report.reformat import exercises_as_table, extract_idea
from labeler.report.tables import Column





class ExerciseListExporter:

    def __init__(self, eq: ExtendedQuerier):
        self.eq = eq

    def exercises_by_pipeline(self):
        return exercises_by_pipeline(self.eq.ex_registry)


    def get_stacked_fields(self, ex_path_lst, formname, selected_field_ids, usernames : list):
        dbquerier = self.eq
        #export_stacked_fields(self.eq, ex_path_lst, formname, field_ids, out_filename, usernames, format)
        form = dbquerier.load_form(formname)
        assert form is not None, f"Form {formname} not found."

        if selected_field_ids is None:
            selected_field_ids = dbquerier.formmgr.get_all_field_ids(formname)
        #export_stacked_fields_given_form(dbquerier, exercise_paths, form, field_ids, out_filename, usernames, format="csv")
        table = self.eq.get_stacked_table(ex_path_lst, form, selected_field_ids, usernames)
        return table
    
        

    def get_compared(self, ex_path_lst, formname, username):

        table = exercises_as_table(ex_path_lst, registry=self.eq.ex_registry)
        test =table.headers()
        # extract ideas
        ideas = []
        
        for rel_path in ex_path_lst:
            execreg_path = self.eq.exercise_to_exreg_path(rel_path)
            #FIXME
            abs_path = self.eq.ereg_registry.absolute_path(execreg_path)
            if os.path.exists(abs_path):
                idea = extract_idea(abs_path)
            else:
                idea = None
            ideas.append(idea)

        if len(ideas) != table.count_rows():
            print("Warning! Different number of ideas")
        if ideas.count(None) != len(ideas):
            c = Column("idea")
            c.add_all(ideas)
            table.add_column(c)

        # labels
        stack = self.get_stacked_fields(ex_path_lst, formname, None, [username])
        if stack.count_rows() != table.count_rows():
            print("Warning! Different number of stacked elements")
        test2 =stack.headers()
        table.join(stack)
        test3 =table.headers()

        return table
    
        

        

        


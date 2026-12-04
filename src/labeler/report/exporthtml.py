from io import TextIOWrapper
import os
from labeler.forms.form import render_form, select_fields
from labeler.platform.interface import RETURN_LINK, default_navigation_pane, simple_form_layout, template_form_layout
from labeler.presentation.content import ContentFormatter, exercise_title, format_html_raw_content
from labeler.presentation.html import columns
from labeler.report.basics import export_exercise_html, sanitize_filename
from labeler.report.exerciselist import ExerciseListExporter
#from labeler.report.queryext import ExtendedQuerier
from labeler.report.queryext import ExtendedQuerier
from labeler.report.querylabels import DBQuerier
from labeler.report.tables import Column, Table, as_row, html_table
from labeler.utils.text.basic import END_LINE



def filter_rows(rows, field_filter, header_present=True):
    """ Filters rows based on a field_filter function.
    Args:
        rows (list of list): The rows to filter.
        field_filter (function): A function that takes a field name and data, and returns True if the row should be included.
    Returns:
        list of list: The filtered rows.
    """
    if header_present:
        header = rows[0]
        rows = rows[1:]
    data_rows = rows
    filtered_rows = []
    for row in data_rows:
        field_name = row[0]
        data = row[1:]
        if field_filter(field_name, data):
            filtered_rows.append(row)

    rows = [header] if header_present else []
    rows += filtered_rows
    return rows


def write_table_to_html(table: Table, filename: str):
    #TODO: html_head and tail
    with open(filename, "wt") as file_out:
        file_out.write(table.to_html())

    


class HtmlExporter(ExerciseListExporter):

    BASIC_STYLE = """
    pre { border-style: solid; border-width: 1px; }
    """

    def __init__(self, eq: ExtendedQuerier):
        #self.ele = ele
        super().__init__(eq)
        self.formatter = ContentFormatter(interactive=False, highlight=True)

    @staticmethod
    def from_dbquerier(dbquerier : DBQuerier):
        eq = ExtendedQuerier.from_dbquerier(dbquerier)
        #ele = ExerciseListExporter(eq)
        return HtmlExporter(eq)



    #TODO: should it be in HtmlExporter?
    def export_exercises_list_to_html(self, exercises_paths : list[str], output_filename : str):
        with open(output_filename, "wt") as file_out:
            file_out.write("<html><head>")
            file_out.write("<style>\n")
            file_out.write(self.BASIC_STYLE)
            file_out.write(self.formatter.get_styles())
            file_out.write("</style>\n")
            file_out.write("</body>\n")

            for rel_path in exercises_paths:
                print("processing:", rel_path)
                html = self.export_exercise_html_from_ref(rel_path)
                
                file_out.write(html + END_LINE)
            file_out.write("</body></html>")


    def export_exercises_by_pipeline(self, output_folder):
        """
        Create HTML file.
        """
        org = self.exercises_by_pipeline()
        with open(os.path.join(output_folder, "index.htm"), "wt") as file_out:
            file_out.write("<html><body>" + END_LINE)
            file_out.write("<ul>" + END_LINE)
            for pline in org:
                pline_filename = sanitize_filename(pline)+".html"
                file_path = os.path.join(output_folder,pline_filename)
                link = f'<li><a href="{file_path}">{pline}</a> ({len(org[pline])} ejercicios)</li>'
                file_out.write(link + END_LINE)
                print(f"exporting pipeline: {pline}")
                self.export_exercises_list_to_html(org[pline], file_path)
            file_out.write("</ul>" + END_LINE)
            file_out.write("</body></html>" + END_LINE)


    def comments_to_html(self, exercise_path, users, comments):
        # path, user1, ... user3, comment1, ..., coment3

        html = self.export_exercise_html_from_ref(exercise_path)
        #See: presentation.content

        #comments
        html +="<h2>Comentarios</h2>"
        html += f'<table>'
        html += "<tr>"

        #users
        for user in users:
            html += f"<th>{user}</th>"

        html += "</tr>"

        # Show comments in horizontal
        html += "<tr>"

        #for cm in comment
        for cmt in comments:
            html += f"<td>{cmt}</td>"

        html += "</tr>"
        html += "</table>"
        return html


    def comments_to_html_vertical(self, exercise_path, users, comments):
        # path, user1, ... user3, comment1, ..., coment3

        html_exc = self.export_exercise_html_from_ref(exercise_path)
        #See: presentation.content

        #comments
        html = '<table>'
        html +="""<colgroup>
        <col span="1" style="width: 60%;">
        <col span="1" style="width: 40%;">
        </colgroup>
        """
        html += "<tr>"
        span_count  = len(users)
        html +=f'<td rowspan="{span_count}">'+html_exc + "</td>"

        html += f"<td><h2>{users[0]}</h2>{comments[0]}</td></tr>"+END_LINE

        #users
        for user, cmt in zip(users[1:],comments[1:]):
            html += f"<tr><td><h2>{user}</h2>{cmt}</td></tr>"+END_LINE

        html += "</table>"
        return html



    def export_exercise_html_from_ref(self, rel_path):
        #data = ex_registry.load_exercise(rel_path)
        data = self.eq.ex_registry.load_resource(rel_path)

        return export_exercise_html(data, rel_path, formatter=self.formatter)


    def stacked_fields_to_html(self, ex_path_lst, formname, select_field_ids, usernames):
        """
        Args:
        - select_field_ids: name of the selected fields. 
          If it is none, all fields are exported.
        """
        table = self.get_stacked_fields(ex_path_lst, formname, select_field_ids,usernames)
        return table.to_html()

    def export_stacked_fields_to_file(self, ex_path_lst, formname, select_field_ids, out_filename, usernames):

      
        with open(out_filename, "wt") as file_out:
            write_html_head(file_out)
            file_out.write("<body>"+ END_LINE)
            table = self.stacked_fields_to_html(ex_path_lst, formname, select_field_ids, usernames)
            file_out.write(table + END_LINE)
            file_out.write("</body></html>"+END_LINE)


        pass


    def export_exercises_to_html(self, ex_path_lst, formname, field_ids, out_filename, usernames, format="horizontal", field_filter=None):
        """
        """

        with open(out_filename, "wt") as file_out:
            write_html_head(file_out)

            file_out.write("<body>"+ END_LINE)

            if format == "horizontal":
                file_out.write("<table>"+ END_LINE)
                file_out.write("<tr>" + END_LINE)
                file_out.write("<td>" + END_LINE)
                file_out.write("Exercise" + END_LINE)
                file_out.write("</td><td>" + END_LINE)
                file_out.write("Fields" + END_LINE)
                file_out.write("</td>" + END_LINE)
                file_out.write("</tr>" + END_LINE)


            for rel_path in ex_path_lst:
                print("processing:", rel_path)


                #file_out.write(comments_to_html_vertical(path, hidden_users,comments) + END_LINE)

                table = self.get_fields_as_table(rel_path, formname, field_ids, usernames)

                rows = table.columns_as_rows()

                if field_filter is not None:
                    rows = filter_rows(rows, field_filter, header_present=False)

                if len(rows) > 0:
                    html_fields = html_table(rows)
                    html_exercise = self.ele.export_exercise_html_from_ref(rel_path)
        
                    #html_fields = self.format_fields_html(rel_path, formname, field_ids, usernames, field_filter=field_filter)
                    
                    if format == "horizontal":
                        file_out.write("<tr>" + END_LINE)
                        file_out.write("<td>" + END_LINE)
                        file_out.write(html_exercise)
                        file_out.write("</td><td>" + END_LINE)
                        file_out.write(html_fields)
                        file_out.write("</td>" + END_LINE)
                        file_out.write("</tr>" + END_LINE)

                    else:
                        file_out.write(html_exercise)
                        file_out.write("<hr>" + END_LINE)
                        file_out.write(html_fields)

            if format == "horizontal":
                file_out.write("</table>" + END_LINE)

            file_out.write("</body></html>"+END_LINE)



    def export_comments_to_html(self, ex_path_lst, user_cmts_mtx, out_filename : str, separate=False):
        

        with open(out_filename, "wt") as file_out:
            write_html_head(file_out)

            file_out.write("<body>"+ END_LINE)

    
            for path, user_cmt_lst in zip(ex_path_lst, user_cmts_mtx):

                hidden_users = [f"user{i}" for i in range(1,len(user_cmt_lst)+1)]
                for i, uc in enumerate(user_cmt_lst):
                    if uc.user == "-":
                        hidden_users[i] = "-"
                comments = [uc.comment for uc in user_cmt_lst]

                file_out.write(self.ele.comments_to_html_vertical(path, hidden_users,comments) + END_LINE)
                file_out.write("<hr>" + END_LINE)

            file_out.write("</body></html>"+END_LINE)


    def get_user_data_row(self, ex_path, formname, fields, username) -> list:

        prx_labels = self.eq.select_prx_labels_for(ex_path, username, formname)
        if prx_labels:

            row = self.eq.get_labels_data_row(prx_labels, username, fields) 
            return row 
        return None

    def get_fields_as_table(self, ex_path, formname, field_ids, usernames) -> Table:
        
        form = self.eq.load_form(formname)
        fields = select_fields(form, field_ids)

        
        #print("fields:", fields)
        #rows = ["fields"]+[field_ids]
        #table = Table(columns = ["fields"]+usernames)
        field_labels = [field["label"] for field in fields] 
        table = Table(field_labels + ["Users"])
        #table.add_rows(rows)

        for i, username in enumerate(usernames):
            #print("username:", username)
            #all label files (from user 'username') that use the form 'formname'.
            #label_files = get_labels_with_form(formname, username)
            row = self.get_user_data_row(ex_path, formname, fields, username)

            #row =  as_row(fields, prx_labels)
            if row:
                #rows.append(row + [username])
                table.add_row(row+ [username])


        #users_col = Column(name="Users")
        #users_col.add_all(users)
        #table.add_column(users_col,0)
        return table



    def format_fields_html(self, ex_path, formname, field_ids, usernames, field_filter=None) -> str:
        """
        Returns a HTML table with the fields for the given exercise path.
        """

        table = self.get_fields_as_table(ex_path, formname, field_ids, usernames)

        rows = table.columns_as_rows()

        if field_filter is not None:
            rows = filter_rows(rows, field_filter)


        #return table.to_html()
        return html_table(rows)
    

    def get_field_differences(self, ex_path_lst, formname, fields, usernames):
        
        
     
        
        table = Table()
        table.add_column(Column(name="Exercise"))
        table.add_column(Column(name=usernames[0]))
        table.add_column(Column(name=usernames[1]))
        table.add_column(Column(name="Comments " + usernames[0]))
        table.add_column(Column(name="Comments " + usernames[1]))



        for rel_path in ex_path_lst:
            print("Processing exercise:", rel_path)

            rows = dict()

            for username in usernames:
                prx_labels = self.eq.select_prx_labels_for(rel_path, username, formname)
                if prx_labels is not None:
                    row = self.eq.get_labels_data_row(prx_labels, username, fields)
                    rows[username] = row

            if len(rows.keys()) == len(usernames):

                values = set([rows[key][0] for key in rows.keys()])

                if len(values) > 1:
                    #file_out.write("<h2>Exercise: {}</h2>".format(rel_path) + END_LINE)
                    html_exercise = self.ele.export_exercise_html_from_ref(rel_path)

                    row = [html_exercise, rows[usernames[0]][0], rows[usernames[1]][0],
                           rows[usernames[0]][1], rows[usernames[1]][1]]
                    table.add_row(row)


                    # get comments
                    #comments = self.eq.get_comments_for_exercise(rel_path, formname, fieldid)

                    pass
                else:
                    # if all values are the same, we skip this exercise
                    print("Skipping exercise with no differences:", rel_path)

                    pass
            else:
                print("Skipping exercise with missing data")
                #file_out.write("<h2>Exercise: {}</h2>".format(rel_path) + END_LINE)
                #file_out.write("<p>Missing data for some users.</p>" + END_LINE)
                pass
        return table


    def export_form_to_html(self, formname, out_filename):
        """
        Export the specified form to the output HTML file.
        """

        form = self.eq.load_form(formname)
        #fields = select_fields(form, None)

        with open(out_filename, "wt") as file_out:
            write_html_head(file_out)

            file_out.write("<body>"+ END_LINE)
            
            file_out.write("<h1>Form: {}</h1>".format(formname) + END_LINE)
            form_html = render_form(form, formname)
            file_out.write(form_html + END_LINE)
            file_out.write("</body></html>"+END_LINE)


    def export_field_differences(self, ex_path_lst, formname, fieldid, out_filename, usernames, field_filter=None):
        """
        Export differences in a field across exercises.
        """

        form = self.eq.load_form(formname)
        # get data for the field in the exercise
        field_ids = [fieldid, "comments"]
        fields = select_fields(form, field_ids)
        assert len(fields) == 2, "Expected two fields: fieldid and comments"
        field_title = fields[0]["label"]
        #print("field_title:", field_title)


        table = self.get_field_differences(self, ex_path_lst, formname, fieldid, usernames, field_filter=field_filter)




        with open(out_filename, "wt") as file_out:
            write_html_head(file_out)

            file_out.write("<body>"+ END_LINE)
            
            file_out.write("<h1>Field Differences for: {}</h1>".format(fieldid) + END_LINE)
            file_out.write("<table>"+ END_LINE)
            col_format = """
<colgroup>
<col style="width: 40%;">
<col style="width: 10%;">
<col style="width: 10%;">
<col style="width: 20%;">
<col style="width: 20%;">
</colgroup>
"""
            file_out.write(col_format + END_LINE)
            file_out.write("<tbody>" + END_LINE)

            file_out.write("<tr>" + END_LINE)

            file_out.write(f'<th rowspan="2">Exercise</th><th colspan="2">{field_title}</th><th colspan="2">Comments</th>' + END_LINE)
            file_out.write("</tr>" + END_LINE)
            file_out.write("<tr>" + END_LINE)
            username_cols = "".join([f'<th>{username}</th>' for username in usernames])
            file_out.write( (username_cols*2) + END_LINE)
            file_out.write("</tr>" + END_LINE)

            file_out.write(table.html_rows() + END_LINE)

            file_out.write("</tbody>" + END_LINE)
            file_out.write("</table>" + END_LINE)

            file_out.write("</body></html>"+END_LINE)


    def get_field_differences(self):
        #TODO
        pass

    def export_field_differences(self, ex_path_lst, formname, fieldid, out_filename, usernames, field_filter=None):
        """
        Export exercises grouped by the value of a certain fieldid, whether it is unanimously True, False, or debated.
        """





def write_html_head(file_out : TextIOWrapper):
    file_out.write("<html>"+ END_LINE)

    file_out.write("<head>"+ END_LINE)
    style = """<style>
                table, th, td {
                    border: 1px solid black; border-collapse: collapse;
                }

                h2 {
                    break-before: always;
                }
</style>
                """
    file_out.write(style+ END_LINE)

    file_out.write("</head>"+ END_LINE)






# See LabelServer.custom_form()
def basic_html_form_and_exercise(formname, form, container):
    """
    Parameters.
    - formname
    - form
    - container: Exercise (loaded with registry.load_resource()).
    """

    formatter = ContentFormatter()

    cnt_type = container["type"]

    #TODO: extract to function
    if cnt_type == "opt-raw":
        html_content = format_html_raw_content(container["content"])
        #if "content" in task:
    elif cnt_type == "full-exercise":
        #TODO: container structure is not uniform across content types.
        html_content = exercise_title(f"Revisión: (?)") + formatter.format_html_exercise(container)
        #TODO: other types
    else:
        raise ValueError("Custom form. Cannot handle content type: %s. %s" % (cnt_type, RETURN_LINK) )        

    labels = form["defaults"]

    html_form = render_form(form,formname, labels)
    nav_pane = default_navigation_pane()


    return simple_form_layout(html_form +"<hr>"+ nav_pane, html_content)


def template_html_form_and_exercise(formname, form, container):
    """
    Parameters.
    - formname
    - form
    - container: Exercise (loaded with registry.load_resource()).
    """
    formatter = ContentFormatter()

    cnt_type = container["type"]

    #TODO: extract to function
    if cnt_type == "opt-raw":
        html_content = format_html_raw_content(container["content"])
        #if "content" in task:
    elif cnt_type == "full-exercise":
        #TODO: container structure is not uniform across content types.
        html_content = exercise_title(f"Revisión: (?)") + formatter.format_html_exercise(container)
        #TODO: other types
    else:
        raise ValueError("Custom form. Cannot handle content type: %s. %s" % (cnt_type, RETURN_LINK) )        

    labels = form["defaults"]

    html_form = render_form(form,formname, labels)
    nav_pane = default_navigation_pane()

    return template_form_layout(html_form +"<hr>"+ nav_pane, html_content)



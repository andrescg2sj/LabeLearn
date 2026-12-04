
import argparse

from config import MAIN_DATABASE
from labeler.platform.interface import page_template
from labeler.report.exporthtml import basic_html_form_and_exercise, template_html_form_and_exercise
from labeler.report.queryext import ExtendedQuerier
from labeler.utils.utils import un_join

DBQUERIER = ExtendedQuerier(MAIN_DATABASE)


def write_gui(exercise_rel_path, formname, output_filename, simple=False):
    
    container = DBQUERIER.ex_registry.load_exercise(exercise_rel_path)
    form = DBQUERIER.load_form(formname)
    
    with open(output_filename, "wt") as file_out:
        if simple:
            file_out.write(basic_html_form_and_exercise(formname, form, container))
        else:
            html, style = template_html_form_and_exercise(formname, form, container)
            file_out.write(page_template(html, style))


if __name__ == "__main__":

    parser = argparse.ArgumentParser(prog='debugui')


    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")
    
    parser_f = subparsers.add_parser('testgui', help='a help')
    parser_f.add_argument('-e', '--exercise', help='path to exercise',required=True)
    parser_f.add_argument('-r', '--relative', action='store_true', help='exercise path is relative to working folder')
    parser_f.add_argument('-f', '--form', help='form name',required=True)
    parser_f.add_argument('-o', '--out', help='output filename', required=True)


    args = parser.parse_args()

    if args.subcommand == "testgui":
        path = args.exercise
        if args.relative:
            path = un_join(MAIN_DATABASE.EXERCISES_PATH, path)
        write_gui(path, args.form, args.out)

        pass
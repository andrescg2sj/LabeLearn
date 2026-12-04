
import argparse
import os

from labeler.forms.form import render_form
from labeler.forms.io import load_form_from_file
from labeler.utils.text.basic import END_LINE

def export_form(input_path, output_path, format):
    form = load_form_from_file(input_path)

    _, filename = os.path.split(input_path)
    basename, ext = os.path.splitext(filename)
    
    if format == "html":
        html_form = render_form(form, basename)
        with open(output_path, "wt") as file_out:
            file_out.write(html_form+ END_LINE)
        
    elif format == "txt":
        raise NotImplementedError("export form to txt not implemented.")
        pass



if __name__ == "__main__":


    parser = argparse.ArgumentParser(prog='sync')
    subparsers = parser.add_subparsers(help='subcommand help', dest="subcommand")

    parser_f = subparsers.add_parser('form', help='export a form to a file.')
    parser_f.add_argument("input", help="path to file containing form.")
    parser_f.add_argument("output", help="path to output file.")
    parser_f.add_argument('-f', "--format", default="html", help='format: html, txt, ...')

    args = parser.parse_args()

    if args.subcommand == "form":
        export_form(args.input, args.output, args.format)
    else:
        parser.print_help()

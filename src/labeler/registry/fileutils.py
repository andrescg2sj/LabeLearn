import os


def change_extension(filename, new_ext):
    base,_ = os.path.splitext(filename)
    if new_ext.startswith('.'):
        return base + new_ext
    return base + "." + new_ext


def unique_filename(path, basename, extension):
    count = 0
    if not extension.startswith("."):
        extension = "."+ extension

    filename =  basename+extension
    dst_path = os.path.join(path,filename)
    while os.path.exists(dst_path):
        count += 1
        filename =  basename+str(count)+extension
        dst_path = os.path.join(path,filename)
    return filename


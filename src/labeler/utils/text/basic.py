def escape(text):
    return text.replace("\n", "\\n")


def unescape(text):
    return text.replace("\\n", "\n")


def truncate(text,length=10):
    if len(text) > length:
        return text[:length] +"..."
    return text


END_LINE = "\n"
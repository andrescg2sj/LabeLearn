


def ulist(elements):
    return "<ul><li>" + "</li><li>".join(elements) + "</li></ul>"

def ordered_list(elements):
    return "<ol><li>" + "</li><li>".join(elements) + "</li></ol>"


def tag(tagname, content):
    return f"<{tagname}>{content}</{tagname}>"


def columns(column_a, column_b):
    html = "<table>"
    html += "<tr><td>"+ column_a + "</td><td>" + column_b + "</td></tr>"
    html += "</table>"
    return html
 

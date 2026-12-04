

#TODO: Create class?

import logging

FORM_SCRIPTS = """

  const form = document.getElementById("mainForm");
  const submitBtn = document.getElementById("submitBtn");
  const missingFields = document.getElementById("missingFields");

  
  function checkAllSelected() {

      
	const radioGroups = [...new Set(
      Array.from(form.querySelectorAll('input[type="radio"]'))
        .map(radio => radio.name)
    )];
    
    
    const allSelected = radioGroups.every(groupName =>
      form.querySelector(`input[name="${groupName}"]:checked`)
    );

    const checkedRadios = form.querySelectorAll('input[type="radio"]:checked');
    
    // The number of selected choices
    const remaining = radioGroups.length - checkedRadios.length;

    if(remaining > 0) {
        missingFields.innerText = `Quedan ${remaining} indicadores por rellenar en este formulario.`;
    } else {
        missingFields.innerText = "Pulse 'Aceptar' para pasar al siguiente ejercicio.";
    }

    submitBtn.style.display = allSelected ? "block" : "none";
  }

  form.addEventListener("change", checkAllSelected);

"""


DEFAULTS = {"radio": 0, "checkbox": False, "text": "", "textarea":""}

NONE_SELECTED = -1


#def default_get(data_dict, key, def_value=""):
#    return data_dict[key] if key in data_dict else def_value

def gen_move_tag(move=None):
    if move:
        return f'<input type="hidden" name="move" value="{move}">'
    return ""


def render_field(field, data={}):
    #TODO: init form with data
    if field["type"] == "textarea":
        #text_box
        text = data.get(field["field_id"], "")
        return f'<p>{field["label"]}</p><textarea name="{field["field_id"]}" rows="4" cols="50">{text}</textarea><br>'

    elif field["type"] == "textfield":
        text = data.get(field["field_id"], "")
        return f'{field["label"]}<input name="{field["field_id"]}" type="text" value="{text}"></input><br>'
            
    elif field["type"] == "checkbox":
        value = data.get(field["field_id"], False)
        #print("value:",value)
        checked = 'checked="True"' if value else ""
        return f'<input name="{field["field_id"]}" type="checkbox" {checked}>{field["label"]}</input><br>'

    elif field["type"] == "radio":
        html = field["label"] + "<ul>"
        selected = data.get(field["field_id"], NONE_SELECTED)
        #print("selected:", selected)
        for i, opt in enumerate(field["options"]):
            checked = 'checked="True"' if i==selected else ""

            html += f'<li><input name="{field["field_id"]}" type="radio" value="{i}" {checked}>{opt}</input></li>'
        html += "</ul><br>"
        #radio
        return html
    raise RuntimeError("wrong field type:"+ field["type"])


def render_form(form, formname, data={}, move=None):
    """
    return: HTML with form
    """



    html = form["title"]+ '<hr /><form id="mainForm" method="post" action="updatecustom">'
    for n, field in enumerate(form["fields"], 1):
        html += f"{n}." + render_field(field, data) + "<br>"
    html += f'<input type="hidden" name="formname" value="{formname}">'
    html += '<input id="submitBtn" type="submit" value="Aceptar"></input>'
    html += "</form>"
    html += '<div id="missingFields"></div>'

    #radioGroups = [field["field_id"] for field in form["fields"] if field["type"] == "radio"]
    #logging.debug("Groups:"+ ",".join(radioGroups))
    return html


def get_field(form, field_id):
    for field in form["fields"]:
        if field["field_id"] == field_id:
            return field
    return None


def encode_value(input_type, value):
    if input_type == "checkbox":
        return True
    elif input_type == "radio":
        return int(value)
    return value


def format_data(form, kwargs):
    new_data = dict()
    for field in form["fields"]:
        key = field["field_id"]
        if key in kwargs:
            logging.debug(f"format data: {key} - {kwargs[key]}")
            value = encode_value(field["type"], kwargs[key])
        else:
            value = DEFAULTS[field["type"]]
        new_data[field["field_id"]] = value
    return new_data


def get_field(form, field_id):
    for field in form["fields"]:
        if field["field_id"] == field_id:
            return field
    return None
    

def select_fields(form, field_ids):
    fields = []
    for fid in field_ids:
        field = get_field(form, fid)
        if field:
            fields.append(field)
    return fields

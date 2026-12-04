from labeler.utils.text.basic import END_LINE

#TODO: Copyable
class CopiableBlock():

    def __init__(self):
        self.codeblock_count = 0

    def open_block(self):
        self.codeblock_count += 1
        return f'<div id="codeblock{self.codeblock_count}">' + END_LINE

    def close_block(self):
        html = "</div>" + END_LINE
        html +=f' <button onclick="copyToClipboard(\'codeblock{self.codeblock_count}\')">copy</button>' + END_LINE
        return html


CLIPBOARD_SCRIPTS = """
function copyToClipboard(elem_id) { // Get the text field var
  copyText = document.getElementById(elem_id);


   // Copy the text inside the text field
  navigator.clipboard.writeText(copyText.innerText);

  // Alert the copied text alert("Copied the text: " + copyText.innerText); 
}

"""


from unidecode import unidecode

def sanitize(text):
    text = unidecode(text)
    text = text.replace(" ", "_")
    #remove acutes, specialcharacters
    return text



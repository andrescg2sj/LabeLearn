from datetime import datetime

import hashlib

def gen_timestamp(time=None, fraction=False):
    if not time:
        time = datetime.now()
    if fraction:
        return time.strftime("%Y%02m%02d-%H%02M%02S.%f")
    return time.strftime("%Y%02m%02d-%H%02M%02S")

def un_join(head, path):
    if path.startswith("./") and not head.startswith("./"):
        head = "./" + head
    if not path.startswith(head):
        return None
    result= path[len(head):]
    if result.startswith("/"):
        return result[1:]
    return result

# See:
# https://platform.openai.com/docs/advanced-usage/reproducible-outputs

FINGERPRINT_LENGTH = 16


def simple_fingerprint(text):
    fullhash = hashlib.sha1(text.encode("UTF-8")).hexdigest()
    return fullhash[:FINGERPRINT_LENGTH]
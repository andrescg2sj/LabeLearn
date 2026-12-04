



import random


def form_ids(data):
    return set(map(lambda f:f["form_id"], data))

def next_id(data: list):
    if len(data) == 0: 
        return "form0"
    value = 1
    ids = form_ids(data)
    new_id = "form%d" % value
    while new_id in ids:
        value += 1
        new_id = "form%d" % value
    return new_id


def list_to_dict(forms_data):
    forms = dict()
    for form in forms_data:
        id = form["form_id"]
        forms[id] = form["exercise"]
    return forms


def options_as_dict(alternatives : list):
    options = dict()
    if "label" in alternatives[0]:
        for alt in alternatives:
            key = alt["label"]
            options[key] = alt
    else:
        labels = ["A","B","C","D"]
        for key, alt in zip(labels, alternatives):
            options[key] = alt
    return options


def max_score_index(options):
    j = 0
    score = options[0]["score"]
    for i, opt in enumerate(options):
        if opt["score"] > score:
            j = i
    return i
        

def single_answer_from_labeled_options(options):
    options_copy = options.copy()
    
    answer = max(options, key=lambda opt:opt["score"]) 
    #i_answer = max_score_index(options_copy)
    question = dict()
    question["answer"] = answer["text"]
    options_copy.remove(answer)

    question["distractors"] = [opt["text"] for opt in options_copy]
    return question




def generate_labeled_options(answer, distractors):
    texts = [answer] + distractors.copy()
    scores = [1,0,0,0]
    #options.append(answer)

    alternatives = []
    for text,score in zip(texts,scores):
        alternatives.append({"text":text, "score":score})

    random.shuffle(alternatives)

    for label, alt in zip(["A","B","C","D"], alternatives):
        alt["label"] = label

    return alternatives

def generate_dict_options(answer, distractors):
    alternatives = generate_labeled_options(answer,distractors)
    return options_as_dict(alternatives)


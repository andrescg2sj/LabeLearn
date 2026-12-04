

def clean_question(text):
    text = text.strip()
    for prefix in ["Pregunta:", "**Pregunta:**"]:
        if text.startswith(prefix):
            text = text[len(prefix):].strip()
    return text


def clean_text(text):
    if text.startswith("**"):
        text = text[2:]
    if text.endswith("**"):
        text = text[:-2]
    return text


def clean_exercise(exercise):
    exercise["question"] = clean_question(exercise["question"])

    if exercise["question"].endswith("**"):
        exercise["question"] = exercise["question"][:-2]

    for d in exercise["options"]:
        d["text"] = clean_text(d["text"])

    return exercise
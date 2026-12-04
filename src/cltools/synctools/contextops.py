"""
Operations with Labeling Contexts
"""


from labeler.platform.labels import LabelingContext


def search_done_tasks(context : LabelingContext, labels_path):
    for i, task in enumerate(context.done):
        if "labels-path" in task and task["labels-path"] == labels_path:
            return i
    return -1




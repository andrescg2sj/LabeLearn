from config import MAIN_DATABASE
from labeler.exercises.contentformat import get_exercise_pipeline
from labeler.registry.registry import Registry
from labeler.report.basics import get_ex_id


EX_REGISTRY = Registry(MAIN_DATABASE.EXERCISES_PATH)


def list_exercises_pipeline(ex_registry=EX_REGISTRY):
    exc_pline = []
    for rel_path in ex_registry.walk():
        if rel_path.endswith(".json"):
            try:
                data = ex_registry.load_exercise(rel_path)
                pline = get_exercise_pipeline(data)
                reg = (rel_path, pline)
                exc_pline.append(reg)
            except:
                pass
    return exc_pline


# show all exercises with their pipelines
def show_exc_pline_list():
    exc_pline = list_exercises_pipeline()
    for reg in exc_pline:
        print("%s: %s"% reg)


def organize_by_pipeline(exc_pline : list):
    """Receives a list of (exercise_id, pipeline) pairs and builds a dictionary 
    that assigns each pipeline name to a list containing all the 
    exercise_ids (relative paths) paired to it.

    Args:
        exc_pline (list): list of pairs (exercise, pipeline)

    Returns:
        dict: _description_
    """
    organized = dict()
    for rel_path, pline in exc_pline:
        pline_list = organized.get(pline, [])
        pline_list.append(rel_path)
        organized[pline] = pline_list
    return organized



# organize exercises by pipeline
def exercises_by_pipeline():
    """
    return: dict() {pipeline_name: [rel_path1,rel_path2, ...], ...}
    """
    organized = dict()
    exc_pline = list_exercises_pipeline()
    return organize_by_pipeline(exc_pline)


def show_exc_by_pipeline():
    org = exercises_by_pipeline()
    for pline in org:
        print("pipeline:", pline)
        for rel_path in org[pline]:
            print("  ", rel_path)


#
# --------------------
# 
#     



def get_ex_id_by_ref(rel_path, ex_registry=EX_REGISTRY):
    #path = ex_registry.absolute_path(rel_path)
    #return get_result_pipeline(path)
    data = ex_registry.load_resource(rel_path)
    return get_ex_id(data)
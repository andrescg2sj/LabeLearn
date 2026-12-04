from config import MAIN_DATABASE
from labeler.platform.labels import ContextFactory, load_labels_from_file

from labeler.registry.registry import Registry

lbl_registry = Registry(MAIN_DATABASE.LABELS_PATH)

cfactory = ContextFactory(lbl_registry)



def _old_get_labels(exc_rel_path):

    all_labels = []
    for lbl_rel_path in lbl_registry.walk():
        #lbl = 
        # TODO: see versions
        #print(lbl_rel_path)
        abs_path = lbl_registry.absolute_path(lbl_rel_path)
        labels = load_labels_from_file(abs_path)
        if "metadata" in labels:
            #print("  metadata")
            if "src-path" in labels["metadata"]:
                print("src-path")
                if labels["metadata"]["src-path"] == exc_rel_path:
                    all_labels.append(labels)

        pass
    return all_labels



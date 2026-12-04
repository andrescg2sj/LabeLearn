
from labeler.platform.labels import LabelingContext
import fnmatch


class ContextExplorer:


    def __init__(self, lc = LabelingContext):
        self.context = lc

    @staticmethod
    def match(params: dict, done_task):
        for key in params:
            if not key in done_task or not fnmatch.fnmatch(done_task[key], params[key]):
                return False
        return True


    def query(self, params : dict):
        matched = []
        for done_task in self.context.done:
            if self.match(params, done_task):
                matched.append(done_task)
        
        return matched
    






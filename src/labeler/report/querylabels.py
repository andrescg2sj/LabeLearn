from config import Database
from labeler.forms.io import FormManager
from labeler.platform.labels import LabelingContext
#FIXME: Singleton?
#from labeler.report.exerciselist import ex_registry
#FIXME: Warning! Dependence on cltools here is bad design.
from labeler.platform.usermanager import UserManager
from labeler.registry.registry import Registry
from labeler.report.ctxmgr import ContextQuerier, DirectContextQuerier


class DBQuerier:



    def __init__(self, database : Database = None, user_mgr : UserManager = None, ctx_qrr : ContextQuerier = None, ex_registry : Registry = None, formmgr : FormManager = None):
        self.registries = {}

        if database is not None:
            self.from_database(database)
            return

        self.database = None
        self.usrMgr = user_mgr
        self.ctxQrr = ctx_qrr
        self.ex_registry = ex_registry
        self.formmgr = formmgr

    @staticmethod
    def as_copy(dbquerier):
        if dbquerier.database is None:
            return DBQuerier(user_mgr = dbquerier.usrMgr, ctx_qrr = dbquerier.ctxQrr, ex_registry = dbquerier.ex_registry, 
                             formmgr = dbquerier.formmgr)
        return DBQuerier(dbquerier.database)



    def from_database(self, database : Database):
        """
        Initialize querier from database.
        """
        self.database = database
        self.usrMgr = UserManager(database)
        self.ctxQrr = DirectContextQuerier(database)
        self.ex_registry = Registry(database.EXERCISES_PATH)
        self.ereg_registry = Registry(database.EXEC_REG_PATH)
        self.formmgr = FormManager(database.FORMS_PATH)

    def add_registry(self, name, path):
        """
        Add a registry to the database.
        """
        self.registries[name] = Registry(path)


    #def get_labels_path_for(self, username):
    #    return os.path.join(self.database.LABELS_PATH, username)


    #def get_abs_labels_path(self, ref,username):
    #    return os.path.join(self.get_labels_path_for(username),ref) 


    def load_labels(self, ref_path):
        """
        Load labels from a file.
        """
        return self.ctxQrr.labels_registry.load_resource(ref_path)


    #TODO: De-couple with TaskManager
    def find_all_prx_labels_for_user(self, username : str):
        """
        Walk through exercises tree. For the specified user, get labels.
        return: dict(): {exercise_path: prx_labels, ...}  where prx_labels is a list 
            (see get_labels_prx_from_ctx()) 
        """
        user = self.usrMgr.get_user(username)
        context = self.ctxQrr.get_context(user)
        
        labels_exc = {}
        for exc_rel_path in self.ex_registry.walk():
            if exc_rel_path.endswith(".json"):

                labels = context.get_labels_prx(exc_rel_path)
                if len(labels) > 0:
                    labels_exc[exc_rel_path] = labels
        return labels_exc



    #TODO: De-couple with TaskManager
    def get_prx_labels(self, exc_rel_path):
        """
        exec_rel_path: relative path to file containing exercise.

        returns: dict of users and labels.
        """

        #labels = []
        labels_dict = {}

        for username in self.usrMgr.users_list():
            labels = self.find_all_prx_labels_for_user(username)
            if exc_rel_path in labels:
                labels_dict[username] = labels[exc_rel_path]
        return labels_dict




    def test_get_labels(self):
        exc_rel_path = "slide22/exercise629.json"
        print("testing:", exc_rel_path)
        labels_dict = self.get_prx_labels(exc_rel_path)
        if sum(len(labels_dict)) > 0:
            print("num labels:", len(labels_dict))
            return
        
    def find_labels_user_loop(self):
        all_labels =  {}
        #TODO: all users.
        for username in self.usrMgr.users_list():

            #new_context = cfactory.load(username, user.storage)
            user_labels = self.find_all_prx_labels_for_user(username)
            #combien all_labels and labels_exc
            for er_path in user_labels:
                exrc_labels = all_labels.get(er_path, {})
                exrc_labels[username] = user_labels[er_path]
                all_labels[er_path] = exrc_labels

        return all_labels

    # process all labels to associate them with exercises

    def find_exercise_labels_for_user(self, exc_rel_path, username):
        user = self.usrMgr.get_user(username)
        context = self.ctxQrr.get_context(user)

        return context.get_labels_prx(exc_rel_path)



    def find_labels_exercise_loop(self):
        labels_exc = {}
        for exc_rel_path in self.ex_registry.walk():
            if exc_rel_path.endswith(".json"):

                labels_dict = {} 
                for username in self.usrMgr.users_list():

                    labels = self.find_exercise_labels_for_user(exc_rel_path, username)
                    if len(labels) > 0:
                        labels_dict[username] = labels
                labels_exc[exc_rel_path] = labels_dict
        return labels_exc

    def unlabeled_exercises(self, prefix=""):
        #exercises = []
        for rel_path in self.ex_registry.walk():
            if prefix != "" and not rel_path.startswith(prefix):
                continue
            labels = self.get_prx_labels(rel_path)
            if len(labels) == 0:
                #exercises.append(rel_path)
                yield rel_path
            pass
        #return exercises



    def labeled_exercises(self, prefix=""):
        #exercises = []
        for rel_path in self.ex_registry.walk():
            if prefix != "" and not rel_path.startswith(prefix):
                continue
            usernames = self.find_all_labels_for_exercise(rel_path)
            if len(usernames) > 0:
                #exercises.append(rel_path)
                yield (rel_path,usernames)
            pass
        #return exercises


    def find_all_labels_for_exercise(self, rel_path : str) -> list[str]:
        """

        Args:
            - rel_path: relative path to exercise.

        Returns:
            - list of user's names that have labeled that exercise.
        """


        labels = self.get_prx_labels(rel_path)
        return list(labels.keys())











# show labels for a single exercise
def find_labels_from_ctx(exc_rel_path : str, context : LabelingContext):
    #TODO    

    pass


#
# 



#



    
#if __name__ == "__main__":
    #list_exercises_pipeline()
    #show_exc_by_pipeline()
    #show_all_labels()
    #test_get_labels()
    #show_all_labels_2()
    
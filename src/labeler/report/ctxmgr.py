#from abc import ABC, abstractmethod
from config import MAIN_DATABASE
from labeler.platform.labels import ContextFactory, LabelingContext
from labeler.platform.users import User
from labeler.registry.registry import Registry


import os


class ContextQuerier:

    def get_context(self, user : User) -> LabelingContext:
        return None
    
    
#TODO: I need to unify this with the server logic.
class DirectContextQuerier(ContextQuerier):

    def __init__(self, database=MAIN_DATABASE, cache=True):
        self.database = database
        self.cache = cache
        self.contexts = {}
        self.labels_registry = Registry(database.LABELS_PATH)
        self.cfactory = ContextFactory(self.labels_registry)
        #print("labels path:", database.LABELS_PATH)


    def get_context(self, user : User) -> LabelingContext:

        #FIXME
        location, filename = os.path.split(user.storage)
        path = self.database.join(self.database.USERS_FOLDER, filename)

        if self.cache:

            if not user.username in self.contexts:
                context = self.cfactory.load(user.username, path)
                self.contexts[user.username] = context
                return context
            return self.contexts[user.username]
        return self.cfactory.load(user.username, path)
    
    
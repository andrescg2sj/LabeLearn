from config import  MAIN_DATABASE
from labeler.platform.labels import ContextFactory, LabelingContext
from labeler.platform.security import mistery
from labeler.platform.users import User
from labeler.registry.registry import Registry
from labeler.utils.text.advanced import sanitize


#TODO: Refactor exposed methods of UserManager to subclass?


import json
import logging
import os

log = logging.getLogger(__name__)
log.setLevel(logging.DEBUG)

TEST_USER = "testuser"
TEST_PASS = "testtest"

ADMIN_USERNAME = "admin"

USERS_STORAGE_FILENAME = "labelusers.json"




# In-memory storage for users and sessions
#TODO: Why not in UserManager?
#users_db = {}




class UserManager:

    def __init__(self, database=MAIN_DATABASE):
        self.database = database
        #self.label_registry = Registry(os.path.join(DATA_PATH, "labels"))
        self.label_registry = Registry(self.database.LABELS_PATH)
        self.context_factory = ContextFactory(self.label_registry)
        self.database.DB_USERS_STORAGE = self.database.from_root(USERS_STORAGE_FILENAME)
        self.users_db = {}
        try:
            self.load_users(self.database.DB_USERS_STORAGE)
            log.info("loadeded %d users" % len(self.users_db.keys()))
        except IOError as e:
            log.warning("Failed loading users! " + str(e))

        self.salt = ""


    def load_users(self, filename):
        log.info("loading users data:"+ filename)
        try:
            with open(filename, "rt") as file_in:
                data = json.load(file_in)
                for register in data:
                    username = register["username"]
                    self.users_db[username] = User(register)
        except Exception as e:
            log.warning("Could not load users:" +  str(e))

            
    def store_users_to_file(self,filename, prepare_user= lambda x : None):
        #TODO: this method is 
        data = []
        for username in self.users_db.keys():
            user = self.users_db[username]
            if prepare_user:
                prepare_user(user)
            #data.append(user.__dict__)
            data.append(user.toJSON())
        with open(filename, "wt") as file_out:
            json.dump(data,file_out)


    def store_users(self):
        for username in self.users_db:
            user = self.users_db[username]
            if self.context_ready(user):
                self.save_user_info(user)
        self.store_users_to_file(self.database.DB_USERS_STORAGE)
        log.debug("Users stored.")

    def remove(self, username):
        #TODO: check for permission. Implement administrator role
        if username in self.users_db:
            del self.users_db[username]
            return
        log.warning("Attempted to remove unknown user:"+username)

    def user_exists(self, username):
        return username in self.users_db
    
    
    def create_user(self, username, plain_password):

        if username in self.users_db:
            return False

        filename = self.generate_storage_filename(username)

        hashed = mistery(plain_password, self.salt)
        user = User(username=username, password=hashed, storage=filename)
        self.create_context(user)
        self.users_db[username] = user
        return True
    
    def set_email(self, username, email):
        user = self.users_db.get(username)
        if user:
            user.email = email
            return True
        return False

    def create_context(self, user, tasks=[]):
        backup_filename = self.database.from_root(sanitize(user.username) +"-backup.csv")
        user.context = self.context_factory.create(user.username, tasks, backup_filename)

    @staticmethod
    def context_ready(user) -> bool:
        #TODO: Refactor to a User's subclass
        return hasattr(user, "context") and user.context


    def generate_storage_filename(self, username):
        basename = sanitize(username)
        return os.path.join(self.database.USERS_FOLDER, basename+ ".json")

    def users_list(self):
        return list(self.users_db.keys())

    #TODO: static?
    def save_user_info(self, user : User):
        user.context.save(user.storage)


    def load_user_info(self,user : User):
        log.debug("Loading user info from: "+user.storage)
        try:
            user.context = self.context_factory.load(user.username, user.storage)
        except IOError as ioe:
            log.warning("Could not load user info. Creating default context")
            self.create_context(user)


    def get_user(self, username) -> User:
        #FIXME: security breach? Can get admin username.
        return self.users_db.get(username)

    def get_user_by_email(self, email) -> User:
        for key in self.users_db:
            #print("test: ",key, self.users_db[key].email)
            if self.users_db[key].email == email:
                return self.users_db[key]
        return None

    def reset_password(self, user, plain_password):
        """

        Args:
            user (User): user whose password is being reset.
            password (str): hashed password.
        """
        user.password = mistery(plain_password, self.salt)
        self.store_users()


    def get_secure_user(self, username, plain_password) -> User:
        user = self.users_db.get(username)
        if user and user.password == mistery(plain_password, self.salt):
            return user
        return None
    
    def get_secure_user_by_email(self, email, plain_password) -> User:
        if email == "" or email is None:
            return None
        for username in self.users_db.keys():
            try:
                user = self.users_db[username]
                if user and user.email == email and user.password == mistery(plain_password, self.salt):
                    return user
            except Exception as e:
                log.error("Error while attempting email login: " + str(e))
                pass
        return None


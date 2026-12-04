



class User:
    def __init__(self, json_data=None, username="", password="", storage=""):
        """_summary_

        Args:
            json_data (_type_, optional): _description_. Defaults to None.
            username (str, optional): _description_. Defaults to "".
            password (str, optional): The password should be ALREADY HASHED.
            storage (str, optional): _description_. Defaults to "".
        """

        if json_data:
            self.__dict__ = json_data
            if not "email" in json_data:
                self.email = None
        else:
            self.username = username
            self.password = password
            self.storage = storage
            self.email = None



    def toJSON(self):
        #self.quiz = None
        #return json.dumps(self, default=lambda o: o.__dict__, 
        #    sort_keys=True, indent=4)
        data = {"username": self.username, "password": self.password, "storage":self.storage, "email":self.email}
        return data
    


#deprecated
class LabellerUser:

    def __init__(self):
        super().__init__(self)
        self.tasks = []
        self.labels = []


            




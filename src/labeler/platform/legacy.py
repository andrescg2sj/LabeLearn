
import csv
import json
import logging
import os

from labeler.exercises.organize import slides_filenames
from labeler.platform.exercisebrowser import FileIndex
from labeler.questions.questionio import load_questions_from_csv

DEFAULT_TAGS = "data/defaulttags-0.2.csv"
#FIXME: deprecated
#OLD_MAIN_DATABASE.EXERCISES_PATH = "data/oldex"
OLD_EXERCISES_PATH = "data/oldex"



class LegacyServer:

    def __init__(self, registry):
        self.registry = registry
        # -------------------------------
        self.exercises = dict()
        self.labels = dict()
        self.default_tags = dict()


        self.load_default_tags()

        logging.info("Creating index...")
        self.exercise_index = FileIndex(self.registry)
        logging.info("Index created.")

        #TODO: remove.
        #self.load_exercises()
        #self.load_contents()
        logging.info("Loaded %d exercises" % len(self.exercises))
        pass




    def load_default_tags(self):

        try:

            with open(DEFAULT_TAGS, "rt") as file_in:

                #self.default_tags = json.load(file_in)

                csvreader = csv.reader(file_in)

                for row in csvreader:

                    ex_id = row[0]

                    tags = row[1]

                    self.default_tags[ex_id] = tags

        except IOError as e:

            logging.warning("Could not load default tags from "+DEFAULT_TAGS)

            logging.warning("Error:",e)





    #FIXME: deprecated? Reference to OLD_EXERCISES_PATH

    def load_exercises(self):

        files = slides_filenames(OLD_EXERCISES_PATH)

        logging.debug("%d slide files found" % len(files))



        for filename in files:

            exercises = load_questions_from_csv(os.path.join(OLD_EXERCISES_PATH, filename))

            for ex in exercises:

                id = ex["id"]

                if id in self.exercises:

                    logging.info("Warning! Duplicated id:", id)

                self.exercises[id] = ex



    def load_contents(self):

        #TODO: this is a test

        with open("data/oldex/optimized-test.json","rt") as file_in:

            registers = json.load(file_in)



        self.contents = dict()

        for i, reg in enumerate(registers):

            OFFSET = 1000

            ctid = str(i+OFFSET)

            self.contents[ctid] = reg

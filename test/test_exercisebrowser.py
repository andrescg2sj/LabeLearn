
import random
from labeler.platform.exercisebrowser import FileIndex
from labeler.registry.registry import Registry
import unittest

from datetime import datetime

class TestExerciseBroser(unittest.TestCase):


    def test_index_after(self):
        reg = Registry("data/exercises")
        ei = FileIndex(reg)

        ei.index = [{"date": datetime(2024,1,5), "path": "file1"},
                         {"date": datetime(2024,5,3), "path": "file2"},
                         {"date": datetime(2024,10,4), "path": "file3"}
                         ]
        
        self.assertEqual(2, ei.find_insert_index(datetime(2024,6,1)),"insert")

        ei.index = []

        for i in range(100):
            day = random.randint(1,28)
            month = random.randint(1,12)
            year = 2024
            date = datetime(year,month,day)
            i = ei.find_insert_index(date)

            ei.index.insert(i, {"date":date, "path": "some/path"})
        
        prev = ei.index[0]["date"]
        for d in ei.index[1:]:
            self.assertGreaterEqual(d["date"], prev, "date list")
            prev = d["date"]
        
            

            
        

        pass

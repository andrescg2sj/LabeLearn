
from labeler.platform.security import mistery

from unittest import TestCase



class TestSecurity(TestCase):


    def test_mistery(self):

        test_words = ["12 34556", "Secret#%56.", "%67/rt.·""$%$%"]

        transformed = [mistery(word) for word in test_words]

        for i, word in enumerate(test_words):
            for j, tr in enumerate(transformed):
                if i == j:
                    self.assertEqual(mistery(word), tr, "Transformation is not consistent.")
                else:
                    self.assertNotEqual(mistery(word), tr, "Transformation collision found.")


        salt = "345"
        transformed_s = [mistery(word, salt) for word in test_words]

        for i, word in enumerate(test_words):
            for j, trs in enumerate(transformed_s):
                if i == j:
                    self.assertEqual(mistery(word,salt), trs, "Transformation is not consistent.")
                    self.assertNotEqual(mistery(word), trs, "The salt has no effect.")
                else:
                    self.assertNotEqual(mistery(word,salt), trs, "Transformation collision found.")



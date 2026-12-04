
import hashlib




def mistery(text : str, salt = ""):

    fullhash = hashlib.sha3_512((text+salt).encode("UTF-8")).hexdigest()
    return fullhash
        
    pass
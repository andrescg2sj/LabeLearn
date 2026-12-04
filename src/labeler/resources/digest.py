from labeler._version import __version__
from labeler.utils.utils import gen_timestamp


import json
import os


class DigestRegister:

    def __init__(self, exec_reg_filename, result_filename):
        self.exec_reg_filename = exec_reg_filename
        self.result_filename = result_filename


class ExperimentSetDigest:

    def __init__(self, package_name : str = None):
        self.registers = []
        self.package_name = package_name
        if self.package_name is None:
            self.package_name = gen_timestamp()



    @staticmethod
    def load(filename):
        with open(filename, "rt") as file_in:
            data = json.load(file_in)
        if isinstance(data, list):
            #old version
            digest.registers = data
            digest.package_name = "<unknown>"
            return digest

        digest = ExperimentSetDigest()
        digest.registers = data["registers"]
        digest.package_name = data["package"]
        return digest


    def __init__(self, filename : str = None):
        if filename:
            self.digest_filename = filename
            with open(self.digest_filename, "rt") as file_in:
                self.registers = json.load(file_in)

        else:

            self.registers = []

    def add_register(self, exec_reg_filename: str = "", result_filename: str = "",register : DigestRegister=None):
        if register:
            self.add_register(register.exec_reg_filename, register.result_filename)
        else:
            self.registers.append({"register":exec_reg_filename, "result": result_filename})

    def count_registers(self):
        return len(self.registers)

    def get_results(self):
        return [register["result"] for register in self.registers]

    def get_exec_regs(self):
        return [register["register"] for register in self.registers if register["register"] is not None]



    def get_register_for_result(self, result=None):
        if result is None and register is None:
            return None
        
        for register in self.registers:
            if register["result"] == result:
                return register
        return None
    
    def get_execreg_for_result(self, result):
        reg = self.get_register_for_result(result=result)
        if reg is None:
            return None
        return reg["register"]
    

    

    def without_paths(self):
        new_digest = ExperimentSetDigest()
        new_digest.package_name = self.package_name
        for reg in self.registers:
            exec_reg = reg["register"]
            filename_out = reg["result"]

            _, er_filename = os.path.split(exec_reg)
            _, res_filename = os.path.split(filename_out)
            new_digest.add_register(er_filename, res_filename)

        return new_digest


    def write(self, tgt_folder: str = None, filename = None):
        if filename:
            self.digest_filename = filename
        else:
            self.digest_filename = os.path.join(tgt_folder, "digest.json")
        print("Writing digest (filename:%s)"% self.digest_filename)
        with open(self.digest_filename, "wt") as file_out:
            json.dump({"version": __version__,
                       "package": self.package_name,
                       "registers": self.registers
                       }
                       , file_out)
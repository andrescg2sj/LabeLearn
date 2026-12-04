



import os

from labeler.resources.digest import ExperimentSetDigest


digest = ExperimentSetDigest.load(os.path.expanduser("~/phd-prj/mcqfactory/trunk/out/20251126-141201/digest.json"))
d2 = digest.without_paths()


print("ex:", len(d2.get_results()))
print("er:", len(d2.get_exec_regs()))

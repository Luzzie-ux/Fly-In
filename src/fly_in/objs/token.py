"""
Token Module
"""


from enum import Enum


class Token(Enum):
    space = ""
    endl = "\n"
    tab = "\t"
    ret = "\r"
    comment = "#"
    drones = "nb_drones:"
    start = "start_hub:"
    hub = "hub:"
    end = "end_hub:"
    connection = "connection:"
    metadata = "[]"

"""
Parser Module
"""

from .symbols import Map, Filetokens


class Parser:
    def __init__(self, files: Filetokens) -> None:
        self.__maps = self.__transform(files)

    @staticmethod
    def __transform(files: Filetokens) -> list[Map]:
        return [Map()]

    def maps(self) -> list[Map]:
        return self.__maps

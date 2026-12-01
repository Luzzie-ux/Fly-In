"""
Parser Module
"""

from .symbols import Filetokens, Map


class ParserError(Exception):
    def __init__(self, msg: str | None) -> None:
        perr = msg
        if not perr:
            perr = "Unknown ParserError found"
        super().__init__(perr)


class Parser:
    def __init__(self, files: Filetokens) -> None:
        self.__maps: list[Map] = []
        for file in files:
            m = self.__main(file)
            self.__maps.append(m)

    def maps(self) -> list[Map]:
        return self.__maps

    @staticmethod
    def __main(file: tuple[str, dict[int, list[str]]]) -> Map:
        name, content = file
        print(f"=== Inspecting {name} ===")
        m = Map(name)
        try:
            print("{")
            for key, value in content.items():
                print(f"{key}: {value!r}")
            print("}")
        except ParserError as perr:
            raise TypeError(f"On {m.name}" + str(perr)) from perr
        return m

"""
Lexer Module
"""


class Lexer:
    def __init__(self, argv: list[str]) -> None:
        self.args = argv
        self.size = len(argv)

    def tokenize(self) -> list[dict[int, list[str]]]: ...

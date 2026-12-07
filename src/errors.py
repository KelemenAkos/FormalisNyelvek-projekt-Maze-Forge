class MazeForgeError(Exception):
    """Alaposztály minden MazeForge hibához."""
    def __init__(self, message: str, line: int = None, column: int = None):
        self.message = message
        self.line = line
        self.column = column
        location = f" [{line}. sor, {column}. oszlop]" if line is not None else ""
        super().__init__(f"{self.__class__.__name__}{location}: {message}")


class LexicalError(MazeForgeError):
    """Ismeretlen karakter vagy hibás token esetén."""
    pass


class ParseError(MazeForgeError):
    """Nyelvtani (szintaktikai) hiba esetén."""
    pass


class SemanticError(MazeForgeError):
    """Jelentéstani hiba esetén (pl. nem létező változó, pályáról lelépés)."""
    pass
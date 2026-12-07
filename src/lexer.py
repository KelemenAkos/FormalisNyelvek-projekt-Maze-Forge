import re
from dataclasses import dataclass
from typing import List
from src.errors import LexicalError


@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, {self.line}:{self.column})"


KEYWORDS = {
    "MAP", "x", "HERO", "AT", "HP", "WALL", "CHEST", "HEAL",
    "MONSTER", "DMG", "QUEST", "VAR", "REPEAT", "TIMES",
    "MOVE", "ATTACK", "CRITICAL", "LOOT", "OPTIONAL",
    "IF", "ELSE", "UP", "DOWN", "LEFT", "RIGHT"
}

TOKEN_SPECS = [
    ("COMMENT",  r"//[^\n]*"),                 # Egysoros megjegyzés
    ("NEWLINE",  r"\n"),                       # Sortörés (sorszám növeléséhez)
    ("SKIP",     r"[ \t\r]+"),                 # Szóközök és tabulátorok
    ("HERO_HP",  r"HERO\.HP\b"),               # Speciális tulajdonság elérés
    ("NUMBER",   r"\d+"),                      # Egész számok
    ("STRING",   r'"[^"\n]*"'),                # Idézőjeles szöveg
    ("EQ",       r"=="),                        # Egyenlőség vizsgálat
    ("ASSIGN",   r"="),                         # Értékadás
    ("GT",       r">"),                         # Nagyobb mint
    ("LT",       r"<"),                         # Kisebb mint
    ("PLUS",     r"\+"),                       # Összeadás
    ("MINUS",    r"-"),                        # Kivonás
    ("LPAREN",   r"\("),                       # (
    ("RPAREN",   r"\)"),                       # )
    ("LBRACE",   r"\{"),                       # {
    ("RBRACE",   r"\}"),                       # }
    ("COMMA",    r","),                        # ,
    ("SEMI",     r";"),                        # ;
    ("IDENT",    r"[A-Za-z_][A-Za-z0-9_]*"),   # Azonosítók és kulcsszavak
    ("MISMATCH", r"."),                        # Bármi más -> lexikális hiba
]

MASTER_REGEX = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPECS))


def tokenize(code: str) -> List[Token]:
    tokens: List[Token] = []
    line = 1
    line_start = 0

    for match in MASTER_REGEX.finditer(code):
        kind = match.lastgroup
        value = match.group()
        column = match.start() - line_start + 1

        if kind == "NEWLINE":
            line += 1
            line_start = match.end()
        elif kind in ("SKIP", "COMMENT"):
            continue
        elif kind == "MISMATCH":
            raise LexicalError(f"Váratlan karakter: {value!r}", line, column)
        else:
            if kind == "IDENT" and value in KEYWORDS:
                kind = value  # A kulcsszavak saját tokentípust kapnak (pl. "MAP", "IF")
            elif kind == "STRING":
                value = value[1:-1]  # Idézőjelek levágása
            tokens.append(Token(kind, value, line, column))

    tokens.append(Token("EOF", "", line, len(code) - line_start + 1))
    return tokens
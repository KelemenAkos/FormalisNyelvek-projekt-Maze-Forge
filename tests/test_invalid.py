from src.errors import LexicalError, ParseError, SemanticError

INVALID_TESTS = [
    # --- Lexikális hibák ---
    {
        "id": "E01",
        "name": "Lexikális hiba: ismeretlen karakter (@)",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; QUEST { @ }',
        "expected_error": LexicalError,
        "expected_msg": "Váratlan karakter: '@'"
    },
    {
        "id": "E02",
        "name": "Lexikális hiba: lezáratlan string literál",
        "code": 'MAP 5 x 5; HERO "Arthur AT (0, 0) HP 10; QUEST { }',
        "expected_error": LexicalError,
        "expected_msg": "Váratlan karakter: '\"'"
    },

    # --- Szintaktikai hibák ---
    {
        "id": "E03",
        "name": "Szintaktikai hiba: hiányzó pontosvessző (;)",
        "code": 'MAP 5 x 5 HERO "A" AT (0, 0) HP 10; QUEST { }',
        "expected_error": ParseError,
        "expected_msg": "'SEMI' token várt"
    },
    {
        "id": "E04",
        "name": "Szintaktikai hiba: hibás sorrend (HERO a MAP előtt)",
        "code": 'HERO "A" AT (0, 0) HP 10; MAP 5 x 5; QUEST { }',
        "expected_error": ParseError,
        "expected_msg": "A programnak a 'MAP' deklarációval kell kezdődnie"
    },
    {
        "id": "E05",
        "name": "Szintaktikai hiba: lezáratlan QUEST blokk (hiányzó })",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; QUEST { MOVE RIGHT;',
        "expected_error": ParseError,
        "expected_msg": "Lezáratlan blokk"
    },
    {
        "id": "E06",
        "name": "Szintaktikai hiba: érvénytelen mozgási irány",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; QUEST { MOVE DIAGONAL; }',
        "expected_error": ParseError,
        "expected_msg": "Irány várt (UP, DOWN, LEFT vagy RIGHT)"
    },

    # --- Szemantikai és futásidejű hibák ---
    {
        "id": "E07",
        "name": "Szemantikai hiba: nem deklarált változó használata",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; QUEST { REPEAT steps TIMES { MOVE RIGHT; } }',
        "expected_error": SemanticError,
        "expected_msg": "Nem deklarált változó: 'steps'"
    },
    {
        "id": "E08",
        "name": "Szemantikai hiba: pályáról való lelépés",
        "code": 'MAP 3 x 3; HERO "A" AT (0, 0) HP 10; QUEST { MOVE LEFT; }',
        "expected_error": SemanticError,
        "expected_msg": "Pályán kívüli koordináta (-1, 0)"
    },
    {
        "id": "E09",
        "name": "Szemantikai hiba: falnak ütközés",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; WALL AT (1, 0); QUEST { MOVE RIGHT; }',
        "expected_error": SemanticError,
        "expected_msg": "Falba ütköztél a(z) (1, 0) mezőn!"
    },
    {
        "id": "E10",
        "name": "Szemantikai hiba: két entitás ugyanazon a mezőn",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 10; WALL AT (2, 2); CHEST AT (2, 2) HEAL 10; QUEST { }',
        "expected_error": SemanticError,
        "expected_msg": "mező már foglalt"
    },
    {
        "id": "E11",
        "name": "Szemantikai hiba: túl messze lévő szörny megtámadása",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 50; MONSTER "Orc" AT (3, 3) HP 20 DMG 5; QUEST { ATTACK "Orc"; }',
        "expected_error": SemanticError,
        "expected_msg": "nincs szomszédos mezőn"
    },
    {
        "id": "E12",
        "name": "Szemantikai hiba: kötelező LOOT üres mezőn",
        "code": 'MAP 5 x 5; HERO "A" AT (0, 0) HP 50; QUEST { LOOT; }',
        "expected_error": SemanticError,
        "expected_msg": "Nincs láda a(z) (0, 0) mezőn"
    }
]
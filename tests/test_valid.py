VALID_TESTS = [
    {
        "id": "V01",
        "name": "Minimális érvényes pálya és üres QUEST",
        "code": 'MAP 3 x 3; HERO "A" AT (0, 0) HP 10; QUEST { }',
        "expected": "Küldetés teljesítve! A túlélte (végső HP: 10/10)."
    },
    {
        "id": "V02",
        "name": "Alapvető mozgások mind a 4 irányba",
        "code": '''
            MAP 5 x 5;
            HERO "Arthur" AT (1, 1) HP 100;
            QUEST {
                MOVE RIGHT;
                MOVE DOWN;
                MOVE LEFT;
                MOVE UP;
            }
        ''',
        "expected": "új pozíció: (1, 1)"
    },
    {
        "id": "V03",
        "name": "Változó deklaráció és aritmetikai kifejezések",
        "code": '''
            MAP 10 x 10;
            HERO "Arthur" AT (0, 0) HP 100;
            QUEST {
                VAR a = 2;
                VAR b = (a + 3) - 1;
                REPEAT b TIMES {
                    MOVE RIGHT;
                }
            }
        ''',
        "expected": "új pozíció: (4, 0)"
    },
    {
        "id": "V04",
        "name": "Láda kinyitása és életerő visszatöltése (max HP limit)",
        "code": '''
            MAP 4 x 4;
            HERO "Arthur" AT (0, 0) HP 100;
            MONSTER "Slime" AT (0, 1) HP 40 DMG 15;
            CHEST AT (1, 0) HEAL 50;
            QUEST {
                ATTACK "Slime";
                MOVE RIGHT;
                LOOT;
            }
        ''',
        "expected": "Láda kinyitva a(z) (1, 0) mezőn: +50 HP (Hős HP: 100)."
    },
    {
        "id": "V05",
        "name": "LOOT OPTIONAL használata üres mezőn",
        "code": '''
            MAP 4 x 4;
            HERO "Arthur" AT (0, 0) HP 100;
            QUEST {
                MOVE RIGHT;
                LOOT OPTIONAL;
            }
        ''',
        "expected": "(OPTIONAL -> kihagyva)"
    },
    {
        "id": "V06",
        "name": "Normál támadás és szörny visszatámadása",
        "code": '''
            MAP 5 x 5;
            HERO "Arthur" AT (0, 0) HP 100;
            MONSTER "Goblin" AT (1, 0) HP 40 DMG 15;
            QUEST {
                ATTACK "Goblin";
            }
        ''',
        "expected": "visszatámadt: -15 HP (Hős HP: 85)"
    },
    {
        "id": "V07",
        "name": "Kritikus támadás (CRITICAL) együtéses győzelemmel",
        "code": '''
            MAP 5 x 5;
            HERO "Arthur" AT (0, 0) HP 100;
            MONSTER "Goblin" AT (1, 0) HP 50 DMG 15;
            QUEST {
                ATTACK "Goblin" CRITICAL;
            }
        ''',
        "expected": "'Goblin' legyőzve!"
    },
    {
        "id": "V08",
        "name": "IF-ELSE elágazás igaz (THEN) ága",
        "code": '''
            MAP 5 x 5;
            HERO "Arthur" AT (0, 0) HP 80;
            QUEST {
                IF HERO.HP > 50 {
                    MOVE RIGHT;
                } ELSE {
                    MOVE DOWN;
                }
            }
        ''',
        "expected": "új pozíció: (1, 0)"
    },
    {
        "id": "V09",
        "name": "IF-ELSE elágazás hamis (ELSE) ága",
        "code": '''
            MAP 5 x 5;
            HERO "Arthur" AT (0, 0) HP 30;
            QUEST {
                IF HERO.HP == 50 {
                    MOVE RIGHT;
                } ELSE {
                    MOVE DOWN;
                }
            }
        ''',
        "expected": "új pozíció: (0, 1)"
    },
    {
        "id": "V10",
        "name": "Egymásba ágyazott REPEAT és IF blokkok",
        "code": '''
            MAP 6 x 6;
            HERO "Arthur" AT (0, 0) HP 100;
            CHEST AT (2, 0) HEAL 20;
            QUEST {
                REPEAT 3 TIMES {
                    MOVE RIGHT;
                    IF HERO.HP < 120 {
                        LOOT OPTIONAL;
                    }
                }
            }
        ''',
        "expected": "Láda kinyitva a(z) (2, 0) mezőn"
    },
    {
        "id": "V11",
        "name": "Határeset: 0-szor lefutó REPEAT ciklus",
        "code": '''
            MAP 4 x 4;
            HERO "Arthur" AT (1, 1) HP 50;
            QUEST {
                REPEAT 0 TIMES {
                    MOVE RIGHT;
                }
            }
        ''',
        "expected": "Arthur túlélte (végső HP: 50/50)"
    },
    {
        "id": "V12",
        "name": "Egysoros kommentek (//) figyelmen kívül hagyása",
        "code": '''
            // Ez egy komment
            MAP 4 x 4; // Pályaméret
            HERO "Arthur" AT (0, 0) HP 100;
            QUEST {
                // MOVE LEFT; (kikapcsolt utasítás)
                MOVE DOWN;
            }
        ''',
        "expected": "új pozíció: (0, 1)"
    }
]
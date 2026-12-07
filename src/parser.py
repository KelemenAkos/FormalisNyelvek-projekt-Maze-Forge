from typing import List
from src.lexer import Token
from src.errors import ParseError
from src.ast_nodes import (
    ProgramNode, MapNode, HeroNode, WallNode, ChestNode, MonsterNode,
    VarDeclNode, MoveNode, AttackNode, LootNode, RepeatNode, IfNode,
    ConditionNode, BinOpNode, NumberNode, VarRefNode, HeroHpNode, CoordNode,
    EntityNode, StatementNode, ExprNode
)


class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def match(self, *token_types: str) -> bool:
        return self.current.type in token_types

    def consume(self, expected_type: str, error_msg: str = None) -> Token:
        tok = self.current
        if tok.type == expected_type:
            self.pos += 1
            return tok
        msg = error_msg or f"'{expected_type}' token várt, de '{tok.type}' ({tok.value!r}) érkezett."
        raise ParseError(msg, tok.line, tok.column)

    # --- Nyelvtani szabályok (EBNF szerint) ---

    def parse(self) -> ProgramNode:
        """program ::= map_decl hero_decl { entity_decl } quest_block ;"""
        start = self.current
        map_decl = self.parse_map_decl()
        hero_decl = self.parse_hero_decl()

        entities: List[EntityNode] = []
        while self.match("WALL", "CHEST", "MONSTER"):
            entities.append(self.parse_entity_decl())

        quest = self.parse_quest_block()
        self.consume("EOF", "A QUEST blokk után nem szerepelhet további utasítás.")

        return ProgramNode(
            map_decl=map_decl,
            hero_decl=hero_decl,
            entities=entities,
            quest=quest,
            line=start.line,
            column=start.column
        )

    def parse_map_decl(self) -> MapNode:
        """map_decl ::= "MAP" expr "x" expr ";" ;"""
        tok = self.consume("MAP", "A programnak a 'MAP' deklarációval kell kezdődnie.")
        width = self.parse_expr()
        self.consume("x", "A pálya méretei között 'x' elválasztó várt (pl. MAP 8 x 6;).")
        height = self.parse_expr()
        self.consume("SEMI")
        return MapNode(width=width, height=height, line=tok.line, column=tok.column)

    def parse_hero_decl(self) -> HeroNode:
        """hero_decl ::= "HERO" STRING "AT" coord "HP" expr ";" ;"""
        tok = self.consume("HERO", "A 'MAP' után a 'HERO' deklaráció következik.")
        name_tok = self.consume("STRING", "A hős nevét idézőjelek között kell megadni.")
        self.consume("AT")
        pos = self.parse_coord()
        self.consume("HP")
        hp = self.parse_expr()
        self.consume("SEMI")
        return HeroNode(name=name_tok.value, pos=pos, hp=hp, line=tok.line, column=tok.column)

    def parse_entity_decl(self) -> EntityNode:
        """entity_decl ::= wall_decl | chest_decl | monster_decl ;"""
        if self.match("WALL"):
            return self.parse_wall_decl()
        elif self.match("CHEST"):
            return self.parse_chest_decl()
        elif self.match("MONSTER"):
            return self.parse_monster_decl()
        tok = self.current
        raise ParseError("Ismeretlen entitás deklaráció.", tok.line, tok.column)

    def parse_wall_decl(self) -> WallNode:
        """wall_decl ::= "WALL" "AT" coord ";" ;"""
        tok = self.consume("WALL")
        self.consume("AT")
        pos = self.parse_coord()
        self.consume("SEMI")
        return WallNode(pos=pos, line=tok.line, column=tok.column)

    def parse_chest_decl(self) -> ChestNode:
        """chest_decl ::= "CHEST" "AT" coord "HEAL" expr ";" ;"""
        tok = self.consume("CHEST")
        self.consume("AT")
        pos = self.parse_coord()
        self.consume("HEAL")
        heal = self.parse_expr()
        self.consume("SEMI")
        return ChestNode(pos=pos, heal=heal, line=tok.line, column=tok.column)

    def parse_monster_decl(self) -> MonsterNode:
        """monster_decl ::= "MONSTER" STRING "AT" coord "HP" expr "DMG" expr ";" ;"""
        tok = self.consume("MONSTER")
        name_tok = self.consume("STRING", "A szörny nevét idézőjelek között kell megadni.")
        self.consume("AT")
        pos = self.parse_coord()
        self.consume("HP")
        hp = self.parse_expr()
        self.consume("DMG")
        dmg = self.parse_expr()
        self.consume("SEMI")
        return MonsterNode(name=name_tok.value, pos=pos, hp=hp, dmg=dmg, line=tok.line, column=tok.column)

    def parse_quest_block(self) -> List[StatementNode]:
        """quest_block ::= "QUEST" block ;"""
        self.consume("QUEST", "Hiányzó 'QUEST' blokk.")
        return self.parse_block()

    def parse_block(self) -> List[StatementNode]:
        """block ::= "{" { statement } "}" ;"""
        self.consume("LBRACE", "Blokk nyitásához '{' karakter várt.")
        stmts: List[StatementNode] = []
        while not self.match("RBRACE", "EOF"):
            stmts.append(self.parse_statement())
        self.consume("RBRACE", "Lezáratlan blokk: '}' karakter várt.")
        return stmts

    def parse_statement(self) -> StatementNode:
        """statement ::= var_decl | move_stmt | attack_stmt | loot_stmt | repeat_stmt | if_stmt ;"""
        if self.match("VAR"):
            return self.parse_var_decl()
        elif self.match("MOVE"):
            return self.parse_move_stmt()
        elif self.match("ATTACK"):
            return self.parse_attack_stmt()
        elif self.match("LOOT"):
            return self.parse_loot_stmt()
        elif self.match("REPEAT"):
            return self.parse_repeat_stmt()
        elif self.match("IF"):
            return self.parse_if_stmt()

        tok = self.current
        raise ParseError(f"Érvénytelen utasítás kezdete: {tok.value!r}", tok.line, tok.column)

    def parse_var_decl(self) -> VarDeclNode:
        """var_decl ::= "VAR" IDENT "=" expr ";" ;"""
        tok = self.consume("VAR")
        ident = self.consume("IDENT", "Változónév várt a 'VAR' kulcsszó után.")
        self.consume("ASSIGN")
        val = self.parse_expr()
        self.consume("SEMI")
        return VarDeclNode(name=ident.value, value=val, line=tok.line, column=tok.column)

    def parse_move_stmt(self) -> MoveNode:
        """move_stmt ::= "MOVE" direction ";" ;"""
        tok = self.consume("MOVE")
        if not self.match("UP", "DOWN", "LEFT", "RIGHT"):
            cur = self.current
            raise ParseError("Irány várt (UP, DOWN, LEFT vagy RIGHT).", cur.line, cur.column)
        dir_tok = self.consume(self.current.type)
        self.consume("SEMI")
        return MoveNode(direction=dir_tok.value, line=tok.line, column=tok.column)

    def parse_attack_stmt(self) -> AttackNode:
        """attack_stmt ::= "ATTACK" STRING [ "CRITICAL" ] ";" ;"""
        tok = self.consume("ATTACK")
        target = self.consume("STRING", "A megtámadott célpont nevét idézőjelben kell megadni.")
        critical = False
        if self.match("CRITICAL"):
            self.consume("CRITICAL")
            critical = True
        self.consume("SEMI")
        return AttackNode(target=target.value, critical=critical, line=tok.line, column=tok.column)

    def parse_loot_stmt(self) -> LootNode:
        """loot_stmt ::= "LOOT" [ "OPTIONAL" ] ";" ;"""
        tok = self.consume("LOOT")
        optional = False
        if self.match("OPTIONAL"):
            self.consume("OPTIONAL")
            optional = True
        self.consume("SEMI")
        return LootNode(optional=optional, line=tok.line, column=tok.column)

    def parse_repeat_stmt(self) -> RepeatNode:
        """repeat_stmt ::= "REPEAT" expr "TIMES" block ;"""
        tok = self.consume("REPEAT")
        count = self.parse_expr()
        self.consume("TIMES", "'TIMES' kulcsszó várt a REPEAT kifejezés után.")
        body = self.parse_block()
        return RepeatNode(count=count, body=body, line=tok.line, column=tok.column)

    def parse_if_stmt(self) -> IfNode:
        """if_stmt ::= "IF" condition block [ "ELSE" block ] ;"""
        tok = self.consume("IF")
        cond = self.parse_condition()
        then_body = self.parse_block()
        else_body = None
        if self.match("ELSE"):
            self.consume("ELSE")
            else_body = self.parse_block()
        return IfNode(condition=cond, then_body=then_body, else_body=else_body, line=tok.line, column=tok.column)

    def parse_condition(self) -> ConditionNode:
        """condition ::= expr ( ">" | "<" | "==" ) expr ;"""
        left = self.parse_expr()
        if not self.match("GT", "LT", "EQ"):
            cur = self.current
            raise ParseError("Összehasonlító operátor várt ('>', '<' vagy '==').", cur.line, cur.column)
        op_tok = self.consume(self.current.type)
        right = self.parse_expr()
        return ConditionNode(left=left, op=op_tok.value, right=right, line=op_tok.line, column=op_tok.column)

    def parse_expr(self) -> ExprNode:
        """expr ::= term { ( "+" | "-" ) term } ;"""
        node = self.parse_term()
        while self.match("PLUS", "MINUS"):
            op_tok = self.consume(self.current.type)
            right = self.parse_term()
            node = BinOpNode(left=node, op=op_tok.value, right=right, line=op_tok.line, column=op_tok.column)
        return node

    def parse_term(self) -> ExprNode:
        """term ::= NUMBER | IDENT | "HERO.HP" | "(" expr ")" ;"""
        tok = self.current
        if self.match("NUMBER"):
            self.consume("NUMBER")
            return NumberNode(value=int(tok.value), line=tok.line, column=tok.column)
        elif self.match("IDENT"):
            self.consume("IDENT")
            return VarRefNode(name=tok.value, line=tok.line, column=tok.column)
        elif self.match("HERO_HP"):
            self.consume("HERO_HP")
            return HeroHpNode(line=tok.line, column=tok.column)
        elif self.match("LPAREN"):
            self.consume("LPAREN")
            expr = self.parse_expr()
            self.consume("RPAREN", "Hiányzó záró zárójel ')'.")
            return expr

        raise ParseError(f"Szám, változó vagy kifejezés várt, de {tok.value!r} érkezett.", tok.line, tok.column)

    def parse_coord(self) -> CoordNode:
        """coord ::= "(" expr "," expr ")" ;"""
        tok = self.consume("LPAREN", "Koordinátához '(' karakter várt.")
        x = self.parse_expr()
        self.consume("COMMA", "A koordináta két értéke között ',' várt.")
        y = self.parse_expr()
        self.consume("RPAREN", "A koordináta lezárásához ')' karakter várt.")
        return CoordNode(x=x, y=y, line=tok.line, column=tok.column)
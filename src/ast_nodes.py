from dataclasses import dataclass, field, fields
from typing import List, Optional, Union


@dataclass
class ASTNode:
    line: int = field(kw_only=True, default=0)
    column: int = field(kw_only=True, default=0)


# --- Kifejezések és segédszerkezetek ---

@dataclass
class NumberNode(ASTNode):
    value: int


@dataclass
class VarRefNode(ASTNode):
    name: str


@dataclass
class HeroHpNode(ASTNode):
    pass


@dataclass
class BinOpNode(ASTNode):
    left: "ExprNode"
    op: str
    right: "ExprNode"


ExprNode = Union[NumberNode, VarRefNode, HeroHpNode, BinOpNode]


@dataclass
class CoordNode(ASTNode):
    x: ExprNode
    y: ExprNode


@dataclass
class ConditionNode(ASTNode):
    left: ExprNode
    op: str
    right: ExprNode


# --- Deklarációk ---

@dataclass
class MapNode(ASTNode):
    width: ExprNode
    height: ExprNode


@dataclass
class HeroNode(ASTNode):
    name: str
    pos: CoordNode
    hp: ExprNode


@dataclass
class WallNode(ASTNode):
    pos: CoordNode


@dataclass
class ChestNode(ASTNode):
    pos: CoordNode
    heal: ExprNode


@dataclass
class MonsterNode(ASTNode):
    name: str
    pos: CoordNode
    hp: ExprNode
    dmg: ExprNode


EntityNode = Union[WallNode, ChestNode, MonsterNode]


# --- Utasítások és blokkok ---

@dataclass
class VarDeclNode(ASTNode):
    name: str
    value: ExprNode


@dataclass
class MoveNode(ASTNode):
    direction: str


@dataclass
class AttackNode(ASTNode):
    target: str
    critical: bool = False


@dataclass
class LootNode(ASTNode):
    optional: bool = False


@dataclass
class RepeatNode(ASTNode):
    count: ExprNode
    body: List["StatementNode"]


@dataclass
class IfNode(ASTNode):
    condition: ConditionNode
    then_body: List["StatementNode"]
    else_body: Optional[List["StatementNode"]] = None


StatementNode = Union[VarDeclNode, MoveNode, AttackNode, LootNode, RepeatNode, IfNode]


@dataclass
class ProgramNode(ASTNode):
    map_decl: MapNode
    hero_decl: HeroNode
    entities: List[EntityNode]
    quest: List[StatementNode]


# --- AST Vizualizáló (a bemutató 3. pontjához) ---

def print_ast(node, indent: str = "", is_last: bool = True, label: str = ""):
    """Szépen formázott, fa-szerű struktúrában írja ki az AST-t a konzolra."""
    branch = "└── " if is_last else "├── "
    prefix = f"{label}: " if label else ""

    if isinstance(node, ASTNode):
        # Primitív mezők összegyűjtése (amelyek nem ASTNode-ok vagy listák)
        node_fields = [f for f in fields(node) if f.name not in ("line", "column")]
        simple_parts = []
        child_fields = []

        for f in node_fields:
            val = getattr(node, f.name)
            if isinstance(val, (ASTNode, list)):
                child_fields.append((f.name, val))
            else:
                simple_parts.append(f"{f.name}={val!r}")

        header = f"{node.__class__.__name__}"
        if simple_parts:
            header += f"({', '.join(simple_parts)})"

        print(f"{indent}{branch}{prefix}{header}")
        new_indent = indent + ("    " if is_last else "│   ")

        for idx, (fname, fval) in enumerate(child_fields):
            last_child = (idx == len(child_fields) - 1)
            print_ast(fval, new_indent, last_child, fname)

    elif isinstance(node, list):
        print(f"{indent}{branch}{prefix}[{len(node)} elem]")
        new_indent = indent + ("    " if is_last else "│   ")
        for idx, item in enumerate(node):
            print_ast(item, new_indent, idx == len(node) - 1)
    else:
        print(f"{indent}{branch}{prefix}{node!r}")
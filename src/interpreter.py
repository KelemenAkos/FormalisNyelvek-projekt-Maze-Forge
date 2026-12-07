import os
import time
from typing import Dict, List, Set, Tuple
from src.errors import SemanticError
from src.ast_nodes import (
    ProgramNode, MapNode, HeroNode, WallNode, ChestNode, MonsterNode,
    VarDeclNode, MoveNode, AttackNode, LootNode, RepeatNode, IfNode,
    ConditionNode, BinOpNode, NumberNode, VarRefNode, HeroHpNode, CoordNode,
    StatementNode, ExprNode
)

# ANSI színkódok a látványosabb terminálos megjelenítéshez
C_RESET  = "\033[0m"
C_GREEN  = "\033[92m"
C_RED    = "\033[91m"
C_YELLOW = "\033[93m"
C_CYAN   = "\033[96m"
C_GRAY   = "\033[90m"
C_PURPLE = "\033[95m"
C_BOLD   = "\033[1m"


class Interpreter:
    def __init__(self, animate: bool = False, delay: float = 0.5):
        self.animate = animate
        self.delay = delay

        self.width: int = 0
        self.height: int = 0
        self.hero_name: str = ""
        self.hero_pos: Tuple[int, int] = (0, 0)
        self.hero_hp: int = 0
        self.hero_max_hp: int = 0

        self.walls: Set[Tuple[int, int]] = set()
        self.chests: Dict[Tuple[int, int], int] = {}
        self.opened_chests: Set[Tuple[int, int]] = set()
        self.monsters: Dict[str, dict] = {}  # név -> {pos, hp, max_hp, dmg}
        self.variables: Dict[str, int] = {}

        self.visited: Set[Tuple[int, int]] = set()
        self.logs: List[str] = []

        self.history: list[dict] = []
        self.last_floating_text: tuple[tuple[int, int], str, tuple[int, int, int]] | None = None

    # --- Segédfüggvények ---

    def _check_bounds(self, x: int, y: int, line: int, col: int, context: str = ""):
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise SemanticError(
                f"Pályán kívüli koordináta ({x}, {y}) {context}. "
                f"Érvényes tartomány: X=[0..{self.width - 1}], Y=[0..{self.height - 1}].",
                line, col
            )

    def _is_occupied(self, pos: Tuple[int, int]) -> bool:
        if pos == self.hero_pos or pos in self.walls or pos in self.chests:
            return True
        return any(m["pos"] == pos and m["hp"] > 0 for m in self.monsters.values())

    def _render_hp_bar(self) -> str:
        bar_len = 10
        filled = max(0, round((self.hero_hp / self.hero_max_hp) * bar_len)) if self.hero_max_hp > 0 else 0
        bar = "█" * filled + "░" * (bar_len - filled)
        color = C_GREEN if self.hero_hp > self.hero_max_hp * 0.5 else (C_YELLOW if self.hero_hp > self.hero_max_hp * 0.25 else C_RED)
        return f"{color}[{bar}] {self.hero_hp}/{self.hero_max_hp} HP{C_RESET}"

    def _record_snapshot(self, event_text: str) -> None:
        self.history.append({
            "width": self.width,
            "height": self.height,
            "hero_name": self.hero_name,
            "hero_pos": self.hero_pos,
            "hero_hp": self.hero_hp,
            "hero_max_hp": self.hero_max_hp,
            "walls": set(self.walls),
            "chests": dict(self.chests),
            "opened_chests": set(self.opened_chests),
            "visited": set(self.visited),
            "monsters": {
                name: {"pos": m["pos"], "hp": m["hp"], "max_hp": m.get("max_hp", m["hp"]), "dmg": m["dmg"]}
                for name, m in self.monsters.items()
            },
            "event": event_text,
            "floating": self.last_floating_text,
        })
        self.last_floating_text = None

    def _render_frame(self, action_banner: str = ""):
        """Képkocka rögzítése a GUI-hoz és opcionális kirajzolása a terminálba."""
        self._record_snapshot(action_banner)

        if not self.animate:
            return
        os.system("cls" if os.name == "nt" else "clear")
        print(f"{C_BOLD}{C_CYAN}=== MAZEFORGE ÉLŐ SZIMULÁCIÓ ==={C_RESET}")
        print(f"Hős: {C_BOLD}{self.hero_name}{C_RESET} | Pozíció: {self.hero_pos} | Életerő: {self._render_hp_bar()}")
        if action_banner:
            print(f"Esemény: {C_YELLOW}{action_banner}{C_RESET}")
        print()
        print(self.render_map(colored=True))
        print("\nLegutóbbi naplóbejegyzések:")
        for entry in self.logs[-5:]:
            print(entry)
        time.sleep(self.delay)

    # --- Kifejezések kiértékelése ---

    def eval_expr(self, node: ExprNode) -> int:
        if isinstance(node, NumberNode):
            return node.value
        elif isinstance(node, HeroHpNode):
            return self.hero_hp
        elif isinstance(node, VarRefNode):
            if node.name not in self.variables:
                raise SemanticError(f"Nem deklarált változó: '{node.name}'.", node.line, node.column)
            return self.variables[node.name]
        elif isinstance(node, BinOpNode):
            left = self.eval_expr(node.left)
            right = self.eval_expr(node.right)
            if node.op == "+":
                return left + right
            elif node.op == "-":
                return left - right
        raise SemanticError("Ismeretlen kifejezéstípus.", node.line, node.column)

    def eval_coord(self, node: CoordNode) -> Tuple[int, int]:
        return (self.eval_expr(node.x), self.eval_expr(node.y))

    def eval_condition(self, node: ConditionNode) -> bool:
        left = self.eval_expr(node.left)
        right = self.eval_expr(node.right)
        if node.op == ">":
            return left > right
        elif node.op == "<":
            return left < right
        elif node.op == "==":
            return left == right
        return False

    # --- Program végrehajtása ---

    def run(self, program: ProgramNode) -> str:
        # 1. Pálya inicializálása
        w = self.eval_expr(program.map_decl.width)
        h = self.eval_expr(program.map_decl.height)
        if w <= 0 or h <= 0 or w > 50 or h > 50:
            raise SemanticError(
                f"Érvénytelen pályaméret ({w}x{h}). A méretnek 1 és 50 között kell lennie.",
                program.map_decl.line, program.map_decl.column
            )
        self.width = w
        self.height = h

        # 2. Hős inicializálása
        hx, hy = self.eval_coord(program.hero_decl.pos)
        self._check_bounds(hx, hy, program.hero_decl.line, program.hero_decl.column, "a hős elhelyezésekor")
        hp = self.eval_expr(program.hero_decl.hp)
        if hp <= 0:
            raise SemanticError("A hős kezdő életerejének pozitívnak kell lennie.", program.hero_decl.line, program.hero_decl.column)

        self.hero_name = program.hero_decl.name
        self.hero_pos = (hx, hy)
        self.hero_hp = hp
        self.hero_max_hp = hp
        self.visited.add(self.hero_pos)
        self.logs.append(f"[START] {self.hero_name} belépett a kazamatába a(z) {self.hero_pos} mezőn (HP: {self.hero_hp}).")

        # 3. Entitások elhelyezése és szemantikai ellenőrzése
        for ent in program.entities:
            pos = self.eval_coord(ent.pos)
            self._check_bounds(pos[0], pos[1], ent.line, ent.column, "entitás elhelyezésekor")

            if self._is_occupied(pos):
                raise SemanticError(f"A(z) {pos} mező már foglalt egy másik objektum által.", ent.line, ent.column)

            if isinstance(ent, WallNode):
                self.walls.add(pos)
            elif isinstance(ent, ChestNode):
                heal = self.eval_expr(ent.heal)
                if heal <= 0:
                    raise SemanticError("A láda gyógyító értékének pozitívnak kell lennie.", ent.line, ent.column)
                self.chests[pos] = heal
            elif isinstance(ent, MonsterNode):
                if ent.name in self.monsters:
                    raise SemanticError(f"Már létezik '{ent.name}' nevű szörny a pályán.", ent.line, ent.column)
                m_hp = self.eval_expr(ent.hp)
                m_dmg = self.eval_expr(ent.dmg)
                if m_hp <= 0 or m_dmg < 0:
                    raise SemanticError("A szörny HP-ja pozitív, sebzése nemnegatív kell legyen.", ent.line, ent.column)
                self.monsters[ent.name] = {"pos": pos, "hp": m_hp, "max_hp": m_hp, "dmg": m_dmg}

        # Kezdőállapot rögzítése / kirajzolása
        self._render_frame("Küldetés indul!")

        # 4. Küldetés (QUEST) utasításainak végrehajtása
        for stmt in program.quest:
            self.exec_stmt(stmt)

        self.logs.append(f"[VÉGE] Küldetés teljesítve! {self.hero_name} túlélte (végső HP: {self.hero_hp}/{self.hero_max_hp}).")
        self._render_frame("KÜLDETÉS TELJESÍTVE!")
        return self.render_report()

    def exec_stmt(self, stmt: StatementNode):
        if isinstance(stmt, VarDeclNode):
            val = self.eval_expr(stmt.value)
            self.variables[stmt.name] = val
            self.logs.append(f"  [VAR] {stmt.name} = {val}")

        elif isinstance(stmt, MoveNode):
            dx, dy = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}[stmt.direction]
            nx, ny = self.hero_pos[0] + dx, self.hero_pos[1] + dy

            self._check_bounds(nx, ny, stmt.line, stmt.column, f"lépéskor ({stmt.direction})")
            if (nx, ny) in self.walls:
                raise SemanticError(f"Falba ütköztél a(z) ({nx}, {ny}) mezőn!", stmt.line, stmt.column)
            if any(m["pos"] == (nx, ny) and m["hp"] > 0 for m in self.monsters.values()):
                raise SemanticError(f"Élő szörny állja el az utat a(z) ({nx}, {ny}) mezőn! Előbb támadd meg.", stmt.line, stmt.column)

            self.hero_pos = (nx, ny)
            self.visited.add(self.hero_pos)
            self.logs.append(f"  [MOVE] Lépés {stmt.direction} -> új pozíció: {self.hero_pos}")
            self._render_frame(f"Lépés: {stmt.direction} -> {self.hero_pos}")

        elif isinstance(stmt, AttackNode):
            if stmt.target not in self.monsters:
                raise SemanticError(f"Nem létező szörnyre támadtál: '{stmt.target}'.", stmt.line, stmt.column)
            monster = self.monsters[stmt.target]
            if monster["hp"] <= 0:
                raise SemanticError(f"A(z) '{stmt.target}' szörny már korábban legyőzetett.", stmt.line, stmt.column)

            mx, my = monster["pos"]
            hx, hy = self.hero_pos
            if abs(mx - hx) + abs(my - hy) != 1:
                raise SemanticError(
                    f"A(z) '{stmt.target}' szörny {monster['pos']} nincs szomszédos mezőn (hős: {self.hero_pos}).",
                    stmt.line, stmt.column
                )

            hero_dmg = 50 if stmt.critical else 25
            monster["hp"] -= hero_dmg
            crit_txt = " (KRITIKUS TALÁLAT!)" if stmt.critical else ""
            self.logs.append(f"  [ATTACK] {self.hero_name} megütötte '{stmt.target}'-t (-{hero_dmg} HP){crit_txt}.")

            # Lebegő sebzésszám a szörny felett a GUI-ban
            dmg_label = f"-{hero_dmg} CRIT!" if stmt.critical else f"-{hero_dmg} HP"
            dmg_color = (255, 215, 64) if stmt.critical else (255, 95, 95)
            self.last_floating_text = (monster["pos"], dmg_label, dmg_color)

            if monster["hp"] <= 0:
                self.logs.append(f"  [WIN] '{stmt.target}' legyőzve!")
                self._render_frame(f"HARC: '{stmt.target}' legyőzve!")
            else:
                self._render_frame(f"HARC: '{stmt.target}' megütve (-{hero_dmg} HP)!")
                self.hero_hp -= monster["dmg"]
                self.logs.append(
                    f"  [COUNTER] '{stmt.target}' (maradék HP: {monster['hp']}) visszatámadt: "
                    f"-{monster['dmg']} HP (Hős HP: {self.hero_hp})."
                )
                # Lebegő sebzésszám a hős felett a visszatámadáskor
                self.last_floating_text = (self.hero_pos, f"-{monster['dmg']} HP", (255, 80, 80))
                self._render_frame(f"HARC: '{stmt.target}' visszatámadt (-{monster['dmg']} HP)!")
                if self.hero_hp <= 0:
                    raise SemanticError(f"{self.hero_name} elesett a harcban '{stmt.target}' ellen!", stmt.line, stmt.column)

        elif isinstance(stmt, LootNode):
            if self.hero_pos in self.chests:
                heal = self.chests.pop(self.hero_pos)
                self.opened_chests.add(self.hero_pos)
                self.hero_hp = min(self.hero_max_hp, self.hero_hp + heal)
                self.logs.append(f"  [LOOT] Láda kinyitva a(z) {self.hero_pos} mezőn: +{heal} HP (Hős HP: {self.hero_hp}).")
                self.last_floating_text = (self.hero_pos, f"+{heal} HP", (80, 240, 130))
                self._render_frame(f"Láda kinyitva: +{heal} HP!")
            elif not stmt.optional:
                raise SemanticError(
                    f"Nincs láda a(z) {self.hero_pos} mezőn (használd a 'LOOT OPTIONAL;' parancsot, ha nem biztos, hogy van ott).",
                    stmt.line, stmt.column
                )
            else:
                self.logs.append(f"  [LOOT] Nincs láda a(z) {self.hero_pos} mezőn (OPTIONAL -> kihagyva).")
                self._render_frame("Keresés: nincs itt láda (OPTIONAL)")

        elif isinstance(stmt, RepeatNode):
            count = self.eval_expr(stmt.count)
            if count < 0:
                raise SemanticError("A REPEAT ciklus ismétlésszáma nem lehet negatív.", stmt.line, stmt.column)
            for _ in range(count):
                for inner in stmt.body:
                    self.exec_stmt(inner)

        elif isinstance(stmt, IfNode):
            if self.eval_condition(stmt.condition):
                for inner in stmt.then_body:
                    self.exec_stmt(inner)
            elif stmt.else_body is not None:
                for inner in stmt.else_body:
                    self.exec_stmt(inner)

    # --- Vizuális kimenet ---

    def render_map(self, colored: bool = False) -> str:
        lines = []
        alive_monsters = {m["pos"] for m in self.monsters.values() if m["hp"] > 0}
        dead_monsters = {m["pos"] for m in self.monsters.values() if m["hp"] <= 0}

        if colored:
            lines.append(
                f"Jelmagyarázat: {C_BOLD}{C_GREEN}◈{C_RESET}=Hős | {C_GRAY}██{C_RESET}=Fal | "
                f"{C_BOLD}{C_YELLOW}■{C_RESET}=Láda | {C_BOLD}{C_RED}☠{C_RESET}=Szörny | "
                f"{C_PURPLE}✝{C_RESET}=Legyőzött | {C_CYAN}•{C_RESET}=Útvonal"
            )
            top_border = "╔" + "══" * self.width + "╗"
            bot_border = "╚" + "══" * self.width + "╝"
            lines.append(top_border)

            for y in range(self.height):
                row_cells = []
                for x in range(self.width):
                    pos = (x, y)
                    if pos == self.hero_pos:
                        cell = f"{C_BOLD}{C_GREEN}◈ {C_RESET}"
                    elif pos in self.walls:
                        cell = f"{C_GRAY}██{C_RESET}"
                    elif pos in alive_monsters:
                        cell = f"{C_BOLD}{C_RED}☠ {C_RESET}"
                    elif pos in self.chests:
                        cell = f"{C_BOLD}{C_YELLOW}■ {C_RESET}"
                    elif pos in dead_monsters:
                        cell = f"{C_PURPLE}✝ {C_RESET}"
                    elif pos in self.opened_chests:
                        cell = f"{C_YELLOW}□ {C_RESET}"
                    elif pos in self.visited:
                        cell = f"{C_CYAN}• {C_RESET}"
                    else:
                        cell = f"{C_GRAY}· {C_RESET}"
                    row_cells.append(cell)
                lines.append("║" + "".join(row_cells) + "║")
            lines.append(bot_border)
        else:
            lines.append("Jelmagyarázat: @ = Hős | # = Fal | C = Láda | M = Élő szörny | x = Legyőzött | * = Bejárt út | . = Üres")
            border = "+" + "-" * (self.width * 2 + 1) + "+"
            lines.append(border)
            for y in range(self.height):
                row_chars = []
                for x in range(self.width):
                    pos = (x, y)
                    if pos == self.hero_pos:
                        ch = "@"
                    elif pos in self.walls:
                        ch = "#"
                    elif pos in alive_monsters:
                        ch = "M"
                    elif pos in self.chests:
                        ch = "C"
                    elif pos in dead_monsters:
                        ch = "x"
                    elif pos in self.opened_chests:
                        ch = "o"
                    elif pos in self.visited:
                        ch = "*"
                    else:
                        ch = "."
                    row_chars.append(ch)
                lines.append("| " + " ".join(row_chars) + " |")
            lines.append(border)

        return "\n".join(lines)

    def render_report(self) -> str:
        lines = []
        lines.append("=== SZIMULÁCIÓS NAPLÓ ===")
        lines.extend(self.logs)
        lines.append("\n=== KAZAMATA VÉGSŐ ÁLLAPOTA ===")
        lines.append(self.render_map(colored=False))
        return "\n".join(lines)
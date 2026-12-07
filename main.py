import sys
from src.lexer import tokenize
from src.parser import Parser
from src.ast_nodes import print_ast
from src.interpreter import Interpreter
from src.errors import MazeForgeError
from src.gui import run_gui


def run_file(
    filepath: str,
    show_tokens: bool = False,
    show_ast: bool = True,
    animate: bool = False,
    gui_mode: bool = False,
):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            source_code = f.read()
    except FileNotFoundError:
        print(f"Hiba: A fájl nem található: {filepath}")
        sys.exit(1)

    try:
        # 1. Lexikális elemzés
        tokens = tokenize(source_code)
        if show_tokens:
            print("=== TOKENEK ===")
            for t in tokens:
                print(" ", t)
            print()

        # 2. Szintaktikai elemzés -> AST
        parser = Parser(tokens)
        ast = parser.parse()

        if show_ast and not animate and not gui_mode:
            print("=== ABSZTRAKT SZINTAXISFA (AST) ===")
            print_ast(ast)
            print()

        # 3. Szemantikai elemzés és végrehajtás
        interpreter = Interpreter(animate=animate, delay=0.5)
        output = interpreter.run(ast)

        if not animate and not gui_mode:
            print(output)

        if gui_mode:
            run_gui(interpreter.history)

    except MazeForgeError as e:
        print(f"\n[FORDÍTÁSI / FUTÁSI HIBA]\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Használat: python main.py <fajl.mf> [--animate] [--gui] [--tokens] [--no-ast]")
        sys.exit(1)

    path = sys.argv[1]
    tokens_flag = "--tokens" in sys.argv
    ast_flag = "--no-ast" not in sys.argv
    gui_flag = "--gui" in sys.argv
    animate_flag = "--animate" in sys.argv and not gui_flag

    run_file(
        path,
        show_tokens=tokens_flag,
        show_ast=ast_flag,
        animate=animate_flag,
        gui_mode=gui_flag,
    )
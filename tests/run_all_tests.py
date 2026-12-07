from src.lexer import tokenize
from src.parser import Parser
from src.interpreter import Interpreter
from src.errors import MazeForgeError
from tests.test_valid import VALID_TESTS
from tests.test_invalid import INVALID_TESTS


def execute_code(code: str) -> str:
    tokens = tokenize(code)
    ast = Parser(tokens).parse()
    return Interpreter().run(ast)


def run_suite():
    passed = 0
    total = len(VALID_TESTS) + len(INVALID_TESTS)

    print("=" * 90)
    print(f"{'ID':<5} | {'TESZT NEVE':<45} | {'STÁTUSZ':<8} | {'RÉSZLETEK'}")
    print("=" * 90)

    # 1. Érvényes tesztek futtatása
    for t in VALID_TESTS:
        try:
            output = execute_code(t["code"])
            if t["expected"] in output:
                status = "PASS"
                passed += 1
                detail = f"Elvárt kimenet megtalálva: '{t['expected']}'"
            else:
                status = "FAIL"
                detail = f"Hiányzó kimenet! Elvárt: '{t['expected']}'"
        except Exception as e:
            status = "FAIL"
            detail = f"Váratlan hiba: {e}"

        print(f"{t['id']:<5} | {t['name']:<45} | {status:<8} | {detail}")

    print("-" * 90)

    # 2. Hibás tesztek futtatása
    for t in INVALID_TESTS:
        try:
            execute_code(t["code"])
            status = "FAIL"
            detail = f"Nem dobott hibát (elvárt: {t['expected_error'].__name__})"
        except t["expected_error"] as e:
            if t["expected_msg"] in str(e):
                status = "PASS"
                passed += 1
                detail = f"Elkapva ({e.__class__.__name__}): {e.message}"
            else:
                status = "FAIL"
                detail = f"Eltérő hibaüzenet: {e.message}"
        except MazeForgeError as e:
            status = "FAIL"
            detail = f"Rossz hibatípus: {e.__class__.__name__} (elvárt: {t['expected_error'].__name__})"

        print(f"{t['id']:<5} | {t['name']:<45} | {status:<8} | {detail}")

    print("=" * 90)
    print(f"ÖSSZESÍTÉS: {passed} / {total} teszteset sikeres ({passed / total * 100:.1f}%).")
    print("=" * 90)


if __name__ == "__main__":
    run_suite()
"""
Round-trip execution tests.

Each test:
  1. Translates a Java snippet with the Translator.
  2. Executes the resulting Python code in a subprocess.
  3. Compares stdout to expected output.
"""
import subprocess
import sys
import textwrap

import pytest

# Import translator from project root
import importlib, pathlib, os
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from main import Translator

PYTHON = sys.executable
translator = Translator()


def run_python(code: str) -> str:
    """Execute Python code string and return stripped stdout."""
    result = subprocess.run(
        [PYTHON, "-c", code],
        capture_output=True, text=True, timeout=10
    )
    if result.returncode != 0:
        raise RuntimeError(f"Python execution failed:\n{result.stderr}")
    return result.stdout.strip()


def translate_and_run(java_code: str) -> str:
    """Translate Java → Python and run it."""
    python_code = translator.translate(textwrap.dedent(java_code))
    return run_python(python_code)


# ─── Tests ───────────────────────────────────────────────────────────────────

class TestRoundTripBasic:
    def test_hello_world(self):
        java = """
        public class Hello {
            public static void main(String[] args) {
                System.out.println("Hello, World!");
            }
        }
        """
        assert translate_and_run(java) == "Hello, World!"

    def test_integer_arithmetic(self):
        java = """
        public class Arith {
            public static void main(String[] args) {
                int a = 10;
                int b = 3;
                System.out.println(a + b);
                System.out.println(a - b);
                System.out.println(a * b);
                System.out.println(a / b);
                System.out.println(a % b);
            }
        }
        """
        out = translate_and_run(java)
        assert out == "13\n7\n30\n3\n1"

    def test_float_division(self):
        # Float literal operands trigger true division (/) in the code generator
        java = """
        public class Div {
            public static void main(String[] args) {
                System.out.println(7.0 / 2.0);
            }
        }
        """
        assert translate_and_run(java) == "3.5"

    def test_boolean_logic(self):
        java = """
        public class Bool {
            public static void main(String[] args) {
                boolean a = true;
                boolean b = false;
                System.out.println(a && b);
                System.out.println(a || b);
                System.out.println(!a);
            }
        }
        """
        out = translate_and_run(java)
        assert out == "False\nTrue\nFalse"


class TestRoundTripControlFlow:
    def test_if_else(self):
        java = """
        public class IfTest {
            public static void main(String[] args) {
                int x = 10;
                if (x > 5) {
                    System.out.println("big");
                } else {
                    System.out.println("small");
                }
            }
        }
        """
        assert translate_and_run(java) == "big"

    def test_while_loop(self):
        java = """
        public class WhileTest {
            public static void main(String[] args) {
                int i = 0;
                while (i < 3) {
                    System.out.println(i);
                    i++;
                }
            }
        }
        """
        assert translate_and_run(java) == "0\n1\n2"

    def test_for_loop(self):
        java = """
        public class ForTest {
            public static void main(String[] args) {
                for (int i = 0; i < 4; i++) {
                    System.out.println(i);
                }
            }
        }
        """
        assert translate_and_run(java) == "0\n1\n2\n3"

    def test_for_each_translation(self):
        """Verify for-each loop translates to 'for x in iterable:' Python syntax."""
        import textwrap as tw
        java = tw.dedent("""
        public class ForEachTest {
            public static void main(String[] args) {
                for (String s : args) {
                    System.out.println(s);
                }
            }
        }
        """)
        python_code = translator.translate(java)
        assert "for s in args:" in python_code


class TestRoundTripMethods:
    def test_static_method_call(self):
        java = """
        public class Methods {
            public static int double_it(int x) {
                return x * 2;
            }
            public static void main(String[] args) {
                System.out.println(double_it(7));
            }
        }
        """
        assert translate_and_run(java) == "14"

    def test_fibonacci(self):
        java = """
        public class Fib {
            public static int fib(int n) {
                if (n <= 1) {
                    return n;
                }
                return fib(n - 1) + fib(n - 2);
            }
            public static void main(String[] args) {
                System.out.println(fib(0));
                System.out.println(fib(1));
                System.out.println(fib(6));
                System.out.println(fib(10));
            }
        }
        """
        assert translate_and_run(java) == "0\n1\n8\n55"

    def test_string_concat(self):
        java = """
        public class StrTest {
            public static void main(String[] args) {
                int n = 42;
                System.out.println("Answer: " + n);
            }
        }
        """
        assert translate_and_run(java) == "Answer: 42"


class TestRoundTripErrorDetection:
    def test_lexer_error_reported(self):
        from src.exceptions import LexerException
        java = "public class Bad { int x = @; }"
        with pytest.raises(Exception):
            translator.translate(java)

    def test_parser_error_reported(self):
        from src.exceptions import Java2PythonException
        java = "public class Bad { int x = ; }"
        with pytest.raises(Exception):
            translator.translate(java)

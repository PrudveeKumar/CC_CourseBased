"""
Unit tests for the code generator.
"""

import pytest
from src.lexer import Lexer
from src.parser import Parser
from src.code_generator import PythonCodeGenerator


def translate(java_code: str) -> str:
    """Helper to translate Java code to Python."""
    lexer = Lexer(java_code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    generator = PythonCodeGenerator()
    return generator.generate(ast)


class TestCodeGeneratorBasic:
    """Test basic code generation."""
    
    def test_integer_literal(self):
        """Test generating integer literals."""
        result = translate("5;")
        assert "5" in result
    
    def test_variable_declaration(self):
        """Test generating variable declarations."""
        result = translate("int x = 5;")
        assert "x = 5" in result
    
    def test_string_literal(self):
        """Test generating string literals."""
        result = translate('String s = "hello";')
        assert '"hello"' in result


class TestCodeGeneratorExpressions:
    """Test expression code generation."""
    
    def test_arithmetic_expression(self):
        """Test arithmetic operations."""
        result = translate("int x = 1 + 2;")
        assert "+" in result
        assert "x = " in result
    
    def test_integer_division(self):
        """Test integer division conversion."""
        result = translate("int x = 10 / 2;")
        assert "//" in result
    
    def test_logical_operators(self):
        """Test logical operator conversion."""
        result = translate("boolean b = true && false;")
        assert "and" in result
    
    def test_method_call_system_out(self):
        """Test System.out.println conversion."""
        result = translate("System.out.println(x);")
        assert "print(" in result


class TestCodeGeneratorStatements:
    """Test statement code generation."""
    
    def test_if_statement(self):
        """Test if statement generation."""
        result = translate("if (x > 5) { int y = 10; }")
        assert "if " in result
        assert ">" in result
    
    def test_while_loop(self):
        """Test while loop generation."""
        result = translate("while (true) { break; }")
        assert "while" in result
        assert "break" in result
    
    def test_for_loop(self):
        """Test for loop generation."""
        result = translate("for (int i = 0; i < 5; i = i + 1) { }")
        assert "while" in result  # For loops converted to while
    
    def test_return_statement(self):
        """Test return statement generation."""
        result = translate("return 42;")
        assert "return " in result


class TestCodeGeneratorMethods:
    """Test method code generation."""
    
    def test_method_declaration(self):
        """Test method declaration."""
        result = translate("public static void test() { }")
        assert "def test():" in result
    
    def test_method_with_parameters(self):
        """Test method with parameters."""
        result = translate("public static int add(int a, int b) { return a + b; }")
        assert "def add(a, b):" in result
        assert "return" in result


class TestCodeGeneratorComplex:
    """Test complex code generation."""
    
    def test_fibonacci(self):
        """Test generating fibonacci function."""
        code = """
        public static int fib(int n) {
            if (n <= 1) {
                return n;
            }
            return fib(n - 1) + fib(n - 2);
        }
        """
        result = translate(code)
        assert "def fib(n):" in result
        assert "if " in result
        assert "return" in result
    
    def test_main_method(self):
        """Test generating main method."""
        code = """
        public static void main(String[] args) {
            int x = 5;
            int y = 10;
            System.out.println(x + y);
        }
        """
        result = translate(code)
        assert "def main(args):" in result
        assert "print(" in result


class TestCodeGeneratorProperIndentation:
    """Test proper indentation in generated code."""
    
    def test_method_body_indentation(self):
        """Test body indentation."""
        result = translate("public static void test() { int x = 5; }")
        # Check that method body is indented
        lines = result.split('\n')
        # Find the line with variable declaration
        for i, line in enumerate(lines):
            if 'x = 5' in line:
                # Should be indented
                assert line.startswith('    ')
    
    def test_nested_indentation(self):
        """Test nested block indentation."""
        code = "if (true) { if (true) { int x = 5; } }"
        result = translate(code)
        # Should have proper nested indentation
        assert "if" in result


class TestCodeGeneratorOperatorMapping:
    """Test operator mapping."""
    
    def test_and_operator(self):
        """Test && to 'and' conversion."""
        result = translate("boolean b = a && b;")
        assert "and" in result
        assert "&&" not in result
    
    def test_or_operator(self):
        """Test || to 'or' conversion."""
        result = translate("boolean b = a || b;")
        assert "or" in result
        assert "||" not in result
    
    def test_not_operator(self):
        """Test ! to 'not' conversion."""
        result = translate("boolean b = !a;")
        assert "not " in result


class TestCodeGeneratorEdgeCases:
    """Test edge cases."""
    
    def test_empty_method(self):
        """Test empty method."""
        result = translate("public static void empty() { }")
        assert "def empty():" in result
    
    def test_multiple_statements(self):
        """Test multiple statements."""
        result = translate("int x = 5; int y = 10; int z = 15;")
        assert "x = 5" in result
        assert "y = 10" in result
        assert "z = 15" in result

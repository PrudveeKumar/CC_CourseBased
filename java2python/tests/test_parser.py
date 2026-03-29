"""
Unit tests for the parser.
"""

import pytest
from src.lexer import Lexer
from src.parser import Parser
from src.ast_nodes import *
from src.exceptions import ParserException


def parse(code: str) -> Program:
    """Helper to lex and parse code."""
    lexer = Lexer(code)
    tokens = lexer.tokenize()
    parser = Parser(tokens)
    return parser.parse()


class TestParserExpressions:
    """Test expression parsing."""
    
    def test_literal_expression(self):
        """Test parsing literals."""
        ast = parse("5;")
        assert isinstance(ast.statements[0], ExpressionStatement)
        assert isinstance(ast.statements[0].expression, IntegerLiteral)
    
    def test_binary_expression(self):
        """Test binary operations."""
        ast = parse("1 + 2;")
        assert isinstance(ast.statements[0].expression, BinaryExpression)
        assert ast.statements[0].expression.operator == '+'
    
    def test_operator_precedence(self):
        """Test operator precedence."""
        ast = parse("1 + 2 * 3;")
        expr = ast.statements[0].expression
        # Should be parsed as 1 + (2 * 3)
        assert isinstance(expr, BinaryExpression)
        assert expr.operator == '+'
        assert isinstance(expr.right, BinaryExpression)
        assert expr.right.operator == '*'


class TestParserStatements:
    """Test statement parsing."""
    
    def test_variable_declaration(self):
        """Test variable declaration."""
        ast = parse("int x = 5;")
        assert isinstance(ast.statements[0], VariableDeclaration)
        assert ast.statements[0].name == 'x'
        assert ast.statements[0].var_type == 'int'
    
    def test_if_statement(self):
        """Test if statement."""
        ast = parse("if (true) { int x = 5; }")
        assert isinstance(ast.statements[0], IfStatement)
    
    def test_while_loop(self):
        """Test while loop."""
        ast = parse("while (true) { int x = 5; }")
        assert isinstance(ast.statements[0], WhileStatement)
    
    def test_for_loop(self):
        """Test for loop."""
        ast = parse("for (int i = 0; i < 5; i = i + 1) { }")
        assert isinstance(ast.statements[0], ForStatement)
    
    def test_return_statement(self):
        """Test return statement."""
        ast = parse("return 5;")
        assert isinstance(ast.statements[0], ReturnStatement)


class TestParserMethods:
    """Test method declaration parsing."""
    
    def test_method_declaration(self):
        """Test parsing method declarations."""
        ast = parse("public static void test() { }")
        assert isinstance(ast.statements[0], MethodDeclaration)
        assert ast.statements[0].name == 'test'
        assert ast.statements[0].return_type == 'void'
    
    def test_method_with_parameters(self):
        """Test method with parameters."""
        ast = parse("public static int add(int a, int b) { return a + b; }")
        method = ast.statements[0]
        assert isinstance(method, MethodDeclaration)
        assert len(method.parameters) == 2
        assert method.parameters[0] == ('int', 'a')
        assert method.parameters[1] == ('int', 'b')


class TestParserComplex:
    """Test parsing complex code."""
    
    def test_method_call(self):
        """Test method call parsing."""
        ast = parse("System.out.println(x);")
        assert isinstance(ast.statements[0], ExpressionStatement)
        assert isinstance(ast.statements[0].expression, MethodCall)
    
    def test_nested_expressions(self):
        """Test nested expressions."""
        ast = parse("int x = (1 + 2) * 3;")
        assert isinstance(ast.statements[0], VariableDeclaration)
    
    def test_ternary_expression(self):
        """Test ternary conditional."""
        ast = parse("int x = a > b ? a : b;")
        decl = ast.statements[0]
        assert isinstance(decl.initializer, ConditionalExpression)


class TestParserErrors:
    """Test error handling."""
    
    def test_missing_semicolon(self):
        """Test error on missing semicolon."""
        with pytest.raises(ParserException):
            parse("int x = 5")
    
    def test_missing_brace(self):
        """Test error on missing brace."""
        with pytest.raises(ParserException):
            parse("if (true) { int x = 5;")


class TestParserRealPrograms:
    """Test parsing real-world-like programs."""
    
    def test_fibonacci(self):
        """Test parsing fibonacci function."""
        code = """
        public static int fib(int n) {
            if (n <= 1) {
                return n;
            }
            return fib(n - 1) + fib(n - 2);
        }
        """
        ast = parse(code)
        assert len(ast.statements) == 1
        assert isinstance(ast.statements[0], MethodDeclaration)
    
    def test_main_method(self):
        """Test parsing main method."""
        code = """
        public static void main(String[] args) {
            int x = 5;
            System.out.println(x);
        }
        """
        ast = parse(code)
        assert len(ast.statements) == 1
        method = ast.statements[0]
        assert method.name == 'main'
        assert len(method.body) == 2

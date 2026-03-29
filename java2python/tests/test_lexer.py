"""
Unit tests for the lexer.
"""

import pytest
from src.lexer import Lexer
from src.token import TokenType
from src.exceptions import LexerException


class TestLexerBasics:
    """Test basic lexer functionality."""
    
    def test_integer_literal(self):
        """Test parsing integer literals."""
        lexer = Lexer("42")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.INTEGER_LITERAL
        assert tokens[0].value == "42"
    
    def test_float_literal(self):
        """Test parsing float literals."""
        lexer = Lexer("3.14f")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.FLOATING_LITERAL
    
    def test_string_literal(self):
        """Test parsing string literals."""
        lexer = Lexer('"hello world"')
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.STRING_LITERAL
        assert tokens[0].value == "hello world"
    
    def test_identifier(self):
        """Test parsing identifiers."""
        lexer = Lexer("myVariable")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.IDENTIFIER
        assert tokens[0].value == "myVariable"
    
    def test_keyword(self):
        """Test parsing keywords."""
        lexer = Lexer("public static void")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.PUBLIC
        assert tokens[1].type == TokenType.STATIC
        assert tokens[2].type == TokenType.VOID


class TestLexerOperators:
    """Test operator tokenization."""
    
    def test_arithmetic_operators(self):
        """Test arithmetic operators."""
        lexer = Lexer("+ - * / % ")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.PLUS
        assert tokens[1].type == TokenType.MINUS
        assert tokens[2].type == TokenType.MULTIPLY
        assert tokens[3].type == TokenType.DIVIDE
        assert tokens[4].type == TokenType.MODULO
    
    def test_comparison_operators(self):
        """Test comparison operators."""
        lexer = Lexer("== != < > <= >=")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.EQ
        assert tokens[1].type == TokenType.NE
        assert tokens[2].type == TokenType.LT
        assert tokens[3].type == TokenType.GT
        assert tokens[4].type == TokenType.LE
        assert tokens[5].type == TokenType.GE
    
    def test_logical_operators(self):
        """Test logical operators."""
        lexer = Lexer("&& || !")
        tokens = lexer.tokenize()
        assert tokens[0].type == TokenType.AND
        assert tokens[1].type == TokenType.OR
        assert tokens[2].type == TokenType.NOT


class TestLexerComments:
    """Test comment handling."""
    
    def test_line_comment(self):
        """Test single-line comments."""
        lexer = Lexer("int x; // This is a comment\nint y;")
        tokens = lexer.tokenize()
        token_types = [t.type for t in tokens]
        assert TokenType.INT in token_types
        assert len(tokens) == 7  # int, x, ;, int, y, ;, EOF
    
    def test_block_comment(self):
        """Test block comments."""
        lexer = Lexer("int /* comment */ x;")
        tokens = lexer.tokenize()
        token_types = [t.type for t in tokens]
        assert TokenType.INT in token_types
        assert TokenType.IDENTIFIER in token_types


class TestLexerErrors:
    """Test error handling."""
    
    def test_unterminated_string(self):
        """Test unterminated string literal."""
        lexer = Lexer('"unterminated')
        with pytest.raises(LexerException):
            lexer.tokenize()


class TestLexerComplex:
    """Test complex code snippets."""
    
    def test_method_signature(self):
        """Test tokenizing a method signature."""
        code = "public static void main(String[] args)"
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        
        types = [t.type for t in tokens if t.type != TokenType.EOF]
        assert TokenType.PUBLIC in types
        assert TokenType.STATIC in types
        assert TokenType.VOID in types
        assert TokenType.LPAREN in types
        assert TokenType.RPAREN in types
    
    def test_full_program(self):
        """Test tokenizing a complete small program."""
        code = """
        public class Test {
            public static void main(String[] args) {
                int x = 5;
                System.out.println(x);
            }
        }
        """
        lexer = Lexer(code)
        tokens = lexer.tokenize()
        assert tokens[-1].type == TokenType.EOF
        assert len(tokens) > 10

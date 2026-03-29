"""
Lexical analyzer for Java code.
"""

from typing import List, Optional
from src.token import Token, TokenType
from src.exceptions import LexerException


class Lexer:
    """
    Lexical analyzer that converts Java source code into tokens.
    """
    
    KEYWORDS = {
        'abstract': TokenType.ABSTRACT,
        'assert': TokenType.ASSERT,
        'boolean': TokenType.BOOLEAN,
        'break': TokenType.BREAK,
        'byte': TokenType.BYTE,
        'case': TokenType.CASE,
        'catch': TokenType.CATCH,
        'char': TokenType.CHAR,
        'class': TokenType.CLASS,
        'const': TokenType.CONST,
        'continue': TokenType.CONTINUE,
        'default': TokenType.DEFAULT,
        'do': TokenType.DO,
        'double': TokenType.DOUBLE,
        'else': TokenType.ELSE,
        'enum': TokenType.ENUM,
        'extends': TokenType.EXTENDS,
        'final': TokenType.FINAL,
        'finally': TokenType.FINALLY,
        'float': TokenType.FLOAT,
        'for': TokenType.FOR,
        'if': TokenType.IF,
        'implements': TokenType.IMPLEMENTS,
        'import': TokenType.IMPORT,
        'instanceof': TokenType.INSTANCEOF,
        'int': TokenType.INT,
        'interface': TokenType.INTERFACE,
        'long': TokenType.LONG,
        'native': TokenType.NATIVE,
        'new': TokenType.NEW,
        'package': TokenType.PACKAGE,
        'private': TokenType.PRIVATE,
        'protected': TokenType.PROTECTED,
        'public': TokenType.PUBLIC,
        'return': TokenType.RETURN,
        'short': TokenType.SHORT,
        'static': TokenType.STATIC,
        'strictfp': TokenType.STRICTFP,
        'super': TokenType.SUPER,
        'switch': TokenType.SWITCH,
        'synchronized': TokenType.SYNCHRONIZED,
        'this': TokenType.THIS,
        'throw': TokenType.THROW,
        'throws': TokenType.THROWS,
        'transient': TokenType.TRANSIENT,
        'try': TokenType.TRY,
        'void': TokenType.VOID,
        'volatile': TokenType.VOLATILE,
        'while': TokenType.WHILE,
        'true': TokenType.TRUE,
        'false': TokenType.FALSE,
        'null': TokenType.NULL,
    }
    
    def __init__(self, source_code: str):
        """Initialize the lexer with source code."""
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def tokenize(self) -> List[Token]:
        """
        Tokenize the entire source code.
        
        Returns:
            List of tokens
            
        Raises:
            LexerException: If an unexpected character is encountered
        """
        while self.pos < len(self.source):
            self._skip_whitespace_and_comments()
            
            if self.pos >= len(self.source):
                break
            
            ch = self.current_char()
            
            # String literals
            if ch == '"':
                self._read_string()
            # Character literals
            elif ch == "'":
                self._read_character()
            # Numbers
            elif ch.isdigit():
                self._read_number()
            # Identifiers and keywords
            elif ch.isalpha() or ch == '_':
                self._read_identifier()
            # Operators and delimiters
            elif not self._read_operator():
                raise LexerException(
                    f"Unexpected character '{ch}'",
                    self.line,
                    self.column
                )
        
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens
    
    def current_char(self) -> Optional[str]:
        """Get the current character without advancing."""
        if self.pos >= len(self.source):
            return None
        return self.source[self.pos]
    
    def peek(self, offset: int = 1) -> Optional[str]:
        """Peek ahead at the next character(s)."""
        pos = self.pos + offset
        if pos >= len(self.source):
            return None
        return self.source[pos]
    
    def advance(self) -> Optional[str]:
        """Advance to the next character and return the current one."""
        if self.pos >= len(self.source):
            return None
        
        ch = self.source[self.pos]
        self.pos += 1
        
        if ch == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        
        return ch
    
    def _skip_whitespace_and_comments(self):
        """Skip whitespace and comments."""
        while self.pos < len(self.source):
            ch = self.current_char()
            
            # Skip whitespace
            if ch in ' \t\r\n':
                self.advance()
            # Skip line comments
            elif ch == '/' and self.peek() == '/':
                self.advance()  # Skip first /
                self.advance()  # Skip second /
                while self.current_char() is not None and self.current_char() != '\n':
                    self.advance()
            # Skip block comments
            elif ch == '/' and self.peek() == '*':
                self.advance()  # Skip /
                self.advance()  # Skip *
                while self.pos < len(self.source) - 1:
                    if self.current_char() == '*' and self.peek() == '/':
                        self.advance()  # Skip *
                        self.advance()  # Skip /
                        break
                    self.advance()
            else:
                break
    
    def _read_string(self):
        """Read a string literal."""
        start_line = self.line
        start_col = self.column
        self.advance()  # Skip opening quote
        
        value = ''
        while self.current_char() is not None and self.current_char() != '"':
            if self.current_char() == '\\':
                self.advance()
                escape = self.current_char()
                if escape == 'n':
                    value += '\n'
                elif escape == 't':
                    value += '\t'
                elif escape == 'r':
                    value += '\r'
                elif escape == '\\':
                    value += '\\'
                elif escape == '"':
                    value += '"'
                elif escape == "'":
                    value += "'"
                else:
                    value += escape
                self.advance()
            else:
                value += self.current_char()
                self.advance()
        
        if self.current_char() != '"':
            raise LexerException(
                "Unterminated string literal",
                start_line,
                start_col
            )
        
        self.advance()  # Skip closing quote
        self.tokens.append(Token(TokenType.STRING_LITERAL, value, start_line, start_col))
    
    def _read_character(self):
        """Read a character literal."""
        start_line = self.line
        start_col = self.column
        self.advance()  # Skip opening quote
        
        if self.current_char() == '\\':
            self.advance()
            escape = self.current_char()
            if escape == 'n':
                value = '\n'
            elif escape == 't':
                value = '\t'
            elif escape == 'r':
                value = '\r'
            elif escape == '\\':
                value = '\\'
            elif escape == "'":
                value = "'"
            else:
                value = escape
            self.advance()
        else:
            value = self.current_char()
            self.advance()
        
        if self.current_char() != "'":
            raise LexerException(
                "Unterminated character literal",
                start_line,
                start_col
            )
        
        self.advance()  # Skip closing quote
        self.tokens.append(Token(TokenType.CHARACTER_LITERAL, value, start_line, start_col))
    
    def _read_number(self):
        """Read a numeric literal."""
        start_line = self.line
        start_col = self.column
        value = ''
        has_dot = False
        
        while self.current_char() is not None and (self.current_char().isdigit() or self.current_char() == '.'):
            if self.current_char() == '.':
                if has_dot:
                    break
                has_dot = True
            value += self.current_char()
            self.advance()
        
        # Handle long suffix (L) or float suffix (f, F)
        if self.current_char() is not None and self.current_char() in 'lL':
            value += self.current_char()
            self.advance()
        elif self.current_char() is not None and self.current_char() in 'fF':
            value += self.current_char()
            self.advance()
            self.tokens.append(Token(TokenType.FLOATING_LITERAL, value, start_line, start_col))
            return
        
        if has_dot:
            self.tokens.append(Token(TokenType.FLOATING_LITERAL, value, start_line, start_col))
        else:
            self.tokens.append(Token(TokenType.INTEGER_LITERAL, value, start_line, start_col))
    
    def _read_identifier(self):
        """Read an identifier or keyword."""
        start_line = self.line
        start_col = self.column
        value = ''
        
        while self.current_char() is not None and (self.current_char().isalnum() or self.current_char() in '_$'):
            value += self.current_char()
            self.advance()
        
        # Check if it's a keyword
        if value in self.KEYWORDS:
            self.tokens.append(Token(self.KEYWORDS[value], value, start_line, start_col))
        else:
            self.tokens.append(Token(TokenType.IDENTIFIER, value, start_line, start_col))
    
    def _read_operator(self) -> bool:
        """
        Read an operator or delimiter.
        
        Returns:
            True if an operator/delimiter was found, False otherwise
        """
        start_line = self.line
        start_col = self.column
        ch = self.current_char()
        
        # Two-character operators
        two_char = ch + (self.peek() or '')
        if two_char == '==':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.EQ, '==', start_line, start_col))
            return True
        elif two_char == '!=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.NE, '!=', start_line, start_col))
            return True
        elif two_char == '<=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.LE, '<=', start_line, start_col))
            return True
        elif two_char == '>=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.GE, '>=', start_line, start_col))
            return True
        elif two_char == '&&':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.AND, '&&', start_line, start_col))
            return True
        elif two_char == '||':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.OR, '||', start_line, start_col))
            return True
        elif two_char == '++':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.INCREMENT, '++', start_line, start_col))
            return True
        elif two_char == '--':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.DECREMENT, '--', start_line, start_col))
            return True
        elif two_char == '<<':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.LEFT_SHIFT, '<<', start_line, start_col))
            return True
        elif two_char == '>>':
            self.advance()
            self.advance()
            if self.current_char() == '>':
                self.advance()
                self.tokens.append(Token(TokenType.UNSIGNED_SHIFT, '>>>', start_line, start_col))
            else:
                self.tokens.append(Token(TokenType.RIGHT_SHIFT, '>>', start_line, start_col))
            return True
        elif two_char == '+=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.PLUS_ASSIGN, '+=', start_line, start_col))
            return True
        elif two_char == '-=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.MINUS_ASSIGN, '-=', start_line, start_col))
            return True
        elif two_char == '*=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.MULTIPLY_ASSIGN, '*=', start_line, start_col))
            return True
        elif two_char == '/=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.DIVIDE_ASSIGN, '/=', start_line, start_col))
            return True
        elif two_char == '%=':
            self.advance()
            self.advance()
            self.tokens.append(Token(TokenType.MODULO_ASSIGN, '%=', start_line, start_col))
            return True
        
        # Single-character operators
        if ch == '+':
            self.advance()
            self.tokens.append(Token(TokenType.PLUS, '+', start_line, start_col))
            return True
        elif ch == '-':
            self.advance()
            self.tokens.append(Token(TokenType.MINUS, '-', start_line, start_col))
            return True
        elif ch == '*':
            self.advance()
            self.tokens.append(Token(TokenType.MULTIPLY, '*', start_line, start_col))
            return True
        elif ch == '/':
            self.advance()
            self.tokens.append(Token(TokenType.DIVIDE, '/', start_line, start_col))
            return True
        elif ch == '%':
            self.advance()
            self.tokens.append(Token(TokenType.MODULO, '%', start_line, start_col))
            return True
        elif ch == '=':
            self.advance()
            self.tokens.append(Token(TokenType.ASSIGN, '=', start_line, start_col))
            return True
        elif ch == '<':
            self.advance()
            self.tokens.append(Token(TokenType.LT, '<', start_line, start_col))
            return True
        elif ch == '>':
            self.advance()
            self.tokens.append(Token(TokenType.GT, '>', start_line, start_col))
            return True
        elif ch == '!':
            self.advance()
            self.tokens.append(Token(TokenType.NOT, '!', start_line, start_col))
            return True
        elif ch == '&':
            self.advance()
            self.tokens.append(Token(TokenType.BIT_AND, '&', start_line, start_col))
            return True
        elif ch == '|':
            self.advance()
            self.tokens.append(Token(TokenType.BIT_OR, '|', start_line, start_col))
            return True
        elif ch == '^':
            self.advance()
            self.tokens.append(Token(TokenType.BIT_XOR, '^', start_line, start_col))
            return True
        elif ch == '~':
            self.advance()
            self.tokens.append(Token(TokenType.BIT_NOT, '~', start_line, start_col))
            return True
        elif ch == '(':
            self.advance()
            self.tokens.append(Token(TokenType.LPAREN, '(', start_line, start_col))
            return True
        elif ch == ')':
            self.advance()
            self.tokens.append(Token(TokenType.RPAREN, ')', start_line, start_col))
            return True
        elif ch == '{':
            self.advance()
            self.tokens.append(Token(TokenType.LBRACE, '{', start_line, start_col))
            return True
        elif ch == '}':
            self.advance()
            self.tokens.append(Token(TokenType.RBRACE, '}', start_line, start_col))
            return True
        elif ch == '[':
            self.advance()
            self.tokens.append(Token(TokenType.LBRACKET, '[', start_line, start_col))
            return True
        elif ch == ']':
            self.advance()
            self.tokens.append(Token(TokenType.RBRACKET, ']', start_line, start_col))
            return True
        elif ch == ';':
            self.advance()
            self.tokens.append(Token(TokenType.SEMICOLON, ';', start_line, start_col))
            return True
        elif ch == ',':
            self.advance()
            self.tokens.append(Token(TokenType.COMMA, ',', start_line, start_col))
            return True
        elif ch == '.':
            self.advance()
            self.tokens.append(Token(TokenType.DOT, '.', start_line, start_col))
            return True
        elif ch == ':':
            self.advance()
            self.tokens.append(Token(TokenType.COLON, ':', start_line, start_col))
            return True
        elif ch == '?':
            self.advance()
            self.tokens.append(Token(TokenType.QUESTION, '?', start_line, start_col))
            return True
        
        return False

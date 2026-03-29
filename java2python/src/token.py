"""
Token definitions for the lexer.
"""

from enum import Enum, auto
from typing import Any


class TokenType(Enum):
    """Enumeration of all token types."""
    
    # Keywords
    ABSTRACT = auto()
    ASSERT = auto()
    BOOLEAN = auto()
    BREAK = auto()
    BYTE = auto()
    CASE = auto()
    CATCH = auto()
    CHAR = auto()
    CLASS = auto()
    CONST = auto()
    CONTINUE = auto()
    DEFAULT = auto()
    DO = auto()
    DOUBLE = auto()
    ELSE = auto()
    ENUM = auto()
    EXTENDS = auto()
    FINAL = auto()
    FINALLY = auto()
    FLOAT = auto()
    FOR = auto()
    IF = auto()
    IMPLEMENTS = auto()
    IMPORT = auto()
    INSTANCEOF = auto()
    INT = auto()
    INTERFACE = auto()
    LONG = auto()
    NATIVE = auto()
    NEW = auto()
    PACKAGE = auto()
    PRIVATE = auto()
    PROTECTED = auto()
    PUBLIC = auto()
    RETURN = auto()
    SHORT = auto()
    STATIC = auto()
    STRICTFP = auto()
    SUPER = auto()
    SWITCH = auto()
    SYNCHRONIZED = auto()
    THIS = auto()
    THROW = auto()
    THROWS = auto()
    TRANSIENT = auto()
    TRY = auto()
    VOID = auto()
    VOLATILE = auto()
    WHILE = auto()
    
    # Literals
    INTEGER_LITERAL = auto()
    FLOATING_LITERAL = auto()
    CHARACTER_LITERAL = auto()
    STRING_LITERAL = auto()
    TRUE = auto()
    FALSE = auto()
    NULL = auto()
    
    # Identifiers
    IDENTIFIER = auto()
    
    # Operators
    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()
    MODULO = auto()
    ASSIGN = auto()
    PLUS_ASSIGN = auto()
    MINUS_ASSIGN = auto()
    MULTIPLY_ASSIGN = auto()
    DIVIDE_ASSIGN = auto()
    MODULO_ASSIGN = auto()
    
    # Comparison operators
    EQ = auto()          # ==
    NE = auto()          # !=
    LT = auto()          # <
    GT = auto()          # >
    LE = auto()          # <=
    GE = auto()          # >=
    
    # Logical operators
    AND = auto()         # &&
    OR = auto()          # ||
    NOT = auto()         # !
    
    # Bitwise operators
    BIT_AND = auto()     # &
    BIT_OR = auto()      # |
    BIT_XOR = auto()     # ^
    BIT_NOT = auto()     # ~
    LEFT_SHIFT = auto()  # <<
    RIGHT_SHIFT = auto() # >>
    UNSIGNED_SHIFT = auto()  # >>>
    
    # Increment/Decrement
    INCREMENT = auto()   # ++
    DECREMENT = auto()   # --
    
    # Delimiters
    LPAREN = auto()      # (
    RPAREN = auto()      # )
    LBRACE = auto()      # {
    RBRACE = auto()      # }
    LBRACKET = auto()    # [
    RBRACKET = auto()    # ]
    SEMICOLON = auto()   # ;
    COMMA = auto()       # ,
    DOT = auto()         # .
    COLON = auto()       # :
    QUESTION = auto()    # ?
    
    # Special
    EOF = auto()
    NEWLINE = auto()


class Token:
    """Represents a single token in the source code."""
    
    def __init__(self, token_type: TokenType, value: Any, line: int, column: int):
        """
        Initialize a token.
        
        Args:
            token_type: The type of the token
            value: The literal value of the token
            line: The line number where the token appears
            column: The column number where the token starts
        """
        self.type = token_type
        self.value = value
        self.line = line
        self.column = column
    
    def __repr__(self) -> str:
        """String representation of token for debugging."""
        if self.value is None:
            return f"Token({self.type.name}, line={self.line}, col={self.column})"
        return f"Token({self.type.name}, '{self.value}', {self.line}:{self.column})"
    
    def __eq__(self, other) -> bool:
        """Check equality between tokens."""
        if not isinstance(other, Token):
            return False
        return (self.type == other.type and 
                self.value == other.value and
                self.line == other.line and
                self.column == other.column)

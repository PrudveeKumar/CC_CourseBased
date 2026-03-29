"""
Custom exceptions for the Java to Python translator.
"""


class Java2PythonException(Exception):
    """Base exception for the translator."""
    pass


class LexerException(Java2PythonException):
    """Exception raised during lexical analysis."""
    
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"Lexer Error at {line}:{column} - {message}")


class ParserException(Java2PythonException):
    """Exception raised during parsing."""
    
    def __init__(self, message: str, line: int = None, column: int = None):
        self.message = message
        self.line = line
        self.column = column
        if line and column:
            super().__init__(f"Parser Error at {line}:{column} - {message}")
        else:
            super().__init__(f"Parser Error - {message}")


class SemanticException(Java2PythonException):
    """Exception raised during semantic analysis."""
    
    def __init__(self, message: str, line: int = None):
        self.message = message
        self.line = line
        if line:
            super().__init__(f"Semantic Error at line {line} - {message}")
        else:
            super().__init__(f"Semantic Error - {message}")


class CodeGenerationException(Java2PythonException):
    """Exception raised during code generation."""
    
    def __init__(self, message: str):
        super().__init__(f"Code Generation Error - {message}")


class TranslationException(Java2PythonException):
    """Exception raised during translation process."""
    
    def __init__(self, message: str):
        super().__init__(f"Translation Error - {message}")

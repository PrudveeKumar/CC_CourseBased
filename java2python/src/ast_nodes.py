"""
Abstract Syntax Tree (AST) node definitions.
"""

from typing import List, Optional, Union, Any, Dict
from abc import ABC, abstractmethod


class ASTNode(ABC):
    """Base class for all AST nodes."""
    
    def __init__(self, line: int = None, column: int = None):
        self.line = line
        self.column = column
    
    @abstractmethod
    def accept(self, visitor):
        """Accept a visitor for the visitor pattern."""
        pass


# === Program and Type Declarations ===

class Program(ASTNode):
    """Root node representing the entire program."""
    
    def __init__(self, statements: List[ASTNode], line: int = None, column: int = None):
        super().__init__(line, column)
        self.statements = statements
    
    def accept(self, visitor):
        return visitor.visit_program(self)


class MethodDeclaration(ASTNode):
    """Represents a method/function declaration."""
    
    def __init__(self, return_type: str, name: str, parameters: List[tuple],
                 body: List[ASTNode], modifiers: List[str] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.return_type = return_type
        self.name = name
        self.parameters = parameters  # List of (type, name) tuples
        self.body = body
        self.modifiers = modifiers or []
    
    def accept(self, visitor):
        return visitor.visit_method_declaration(self)


class VariableDeclaration(ASTNode):
    """Represents a variable declaration."""
    
    def __init__(self, var_type: str, name: str, initializer: Optional[ASTNode] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.var_type = var_type
        self.name = name
        self.initializer = initializer
    
    def accept(self, visitor):
        return visitor.visit_variable_declaration(self)


# === Statements ===

class Block(ASTNode):
    """Represents a block of statements."""
    
    def __init__(self, statements: List[ASTNode], line: int = None, column: int = None):
        super().__init__(line, column)
        self.statements = statements
    
    def accept(self, visitor):
        return visitor.visit_block(self)


class IfStatement(ASTNode):
    """Represents an if/else statement."""
    
    def __init__(self, condition: ASTNode, then_branch: ASTNode,
                 else_branch: Optional[ASTNode] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
    
    def accept(self, visitor):
        return visitor.visit_if_statement(self)


class WhileStatement(ASTNode):
    """Represents a while loop."""
    
    def __init__(self, condition: ASTNode, body: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.condition = condition
        self.body = body
    
    def accept(self, visitor):
        return visitor.visit_while_statement(self)


class ForStatement(ASTNode):
    """Represents a for loop."""
    
    def __init__(self, initializer: Optional[ASTNode], condition: Optional[ASTNode],
                 update: Optional[ASTNode], body: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.initializer = initializer
        self.condition = condition
        self.update = update
        self.body = body
    
    def accept(self, visitor):
        return visitor.visit_for_statement(self)


class ForEachStatement(ASTNode):
    """Represents a Java enhanced for-each loop: for (Type var : iterable)."""

    def __init__(self, var_type: str, var_name: str, iterable: ASTNode, body: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.var_type = var_type
        self.var_name = var_name
        self.iterable = iterable
        self.body = body

    def accept(self, visitor):
        return visitor.visit_for_each_statement(self)


class DoWhileStatement(ASTNode):
    """Represents a do-while loop."""
    
    def __init__(self, body: ASTNode, condition: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.body = body
        self.condition = condition
    
    def accept(self, visitor):
        return visitor.visit_do_while_statement(self)


class ReturnStatement(ASTNode):
    """Represents a return statement."""
    
    def __init__(self, value: Optional[ASTNode] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.value = value
    
    def accept(self, visitor):
        return visitor.visit_return_statement(self)


class BreakStatement(ASTNode):
    """Represents a break statement."""
    
    def __init__(self, label: Optional[str] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.label = label
    
    def accept(self, visitor):
        return visitor.visit_break_statement(self)


class ContinueStatement(ASTNode):
    """Represents a continue statement."""
    
    def __init__(self, label: Optional[str] = None,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.label = label
    
    def accept(self, visitor):
        return visitor.visit_continue_statement(self)


class ExpressionStatement(ASTNode):
    """Represents an expression statement."""
    
    def __init__(self, expression: ASTNode, line: int = None, column: int = None):
        super().__init__(line, column)
        self.expression = expression
    
    def accept(self, visitor):
        return visitor.visit_expression_statement(self)


class Empty(ASTNode):
    """Represents an empty statement."""
    
    def accept(self, visitor):
        return visitor.visit_empty(self)


# === Expressions ===

class BinaryExpression(ASTNode):
    """Represents a binary operation."""
    
    def __init__(self, left: ASTNode, operator: str, right: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.left = left
        self.operator = operator
        self.right = right
    
    def accept(self, visitor):
        return visitor.visit_binary_expression(self)


class UnaryExpression(ASTNode):
    """Represents a unary operation."""
    
    def __init__(self, operator: str, operand: ASTNode, is_prefix: bool = True,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.operator = operator
        self.operand = operand
        self.is_prefix = is_prefix
    
    def accept(self, visitor):
        return visitor.visit_unary_expression(self)


class Assignment(ASTNode):
    """Represents an assignment expression."""
    
    def __init__(self, target: ASTNode, value: ASTNode, operator: str = '=',
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.target = target
        self.value = value
        self.operator = operator
    
    def accept(self, visitor):
        return visitor.visit_assignment(self)


class FieldAccess(ASTNode):
    """Represents field access (e.g., obj.field)."""
    
    def __init__(self, object_expr: ASTNode, field: str,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.object = object_expr
        self.field = field
    
    def accept(self, visitor):
        return visitor.visit_field_access(self)


class MethodCall(ASTNode):
    """Represents a method call."""
    
    def __init__(self, receiver: Optional[ASTNode], name: str, arguments: List[ASTNode],
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.receiver = receiver
        self.name = name
        self.arguments = arguments
    
    def accept(self, visitor):
        return visitor.visit_method_call(self)


class ArrayAccess(ASTNode):
    """Represents array access (e.g., arr[index])."""
    
    def __init__(self, array: ASTNode, index: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.array = array
        self.index = index
    
    def accept(self, visitor):
        return visitor.visit_array_access(self)


class NewExpression(ASTNode):
    """Represents object instantiation (new operator)."""
    
    def __init__(self, class_name: str, arguments: List[ASTNode],
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.class_name = class_name
        self.arguments = arguments
    
    def accept(self, visitor):
        return visitor.visit_new_expression(self)


class CastExpression(ASTNode):
    """Represents a cast expression."""
    
    def __init__(self, target_type: str, expression: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.target_type = target_type
        self.expression = expression
    
    def accept(self, visitor):
        return visitor.visit_cast_expression(self)


class ConditionalExpression(ASTNode):
    """Represents a ternary conditional expression."""
    
    def __init__(self, condition: ASTNode, true_expr: ASTNode, false_expr: ASTNode,
                 line: int = None, column: int = None):
        super().__init__(line, column)
        self.condition = condition
        self.true_expr = true_expr
        self.false_expr = false_expr
    
    def accept(self, visitor):
        return visitor.visit_conditional_expression(self)


# === Literals ===

class IntegerLiteral(ASTNode):
    """Represents an integer literal."""
    
    def __init__(self, value: Union[int, str], line: int = None, column: int = None):
        super().__init__(line, column)
        self.value = int(str(value).rstrip('lL'))
    
    def accept(self, visitor):
        return visitor.visit_integer_literal(self)


class FloatLiteral(ASTNode):
    """Represents a floating-point literal."""
    
    def __init__(self, value: Union[float, str], line: int = None, column: int = None):
        super().__init__(line, column)
        self.value = float(str(value).rstrip('fF'))
    
    def accept(self, visitor):
        return visitor.visit_float_literal(self)


class StringLiteral(ASTNode):
    """Represents a string literal."""
    
    def __init__(self, value: str, line: int = None, column: int = None):
        super().__init__(line, column)
        self.value = value
    
    def accept(self, visitor):
        return visitor.visit_string_literal(self)


class CharacterLiteral(ASTNode):
    """Represents a character literal."""
    
    def __init__(self, value: str, line: int = None, column: int = None):
        super().__init__(line, column)
        self.value = value
    
    def accept(self, visitor):
        return visitor.visit_character_literal(self)


class BooleanLiteral(ASTNode):
    """Represents a boolean literal."""
    
    def __init__(self, value: Union[bool, str], line: int = None, column: int = None):
        super().__init__(line, column)
        if isinstance(value, str):
            self.value = value.lower() == 'true'
        else:
            self.value = value
    
    def accept(self, visitor):
        return visitor.visit_boolean_literal(self)


class NullLiteral(ASTNode):
    """Represents the null literal."""
    
    def accept(self, visitor):
        return visitor.visit_null_literal(self)


class Identifier(ASTNode):
    """Represents an identifier."""
    
    def __init__(self, name: str, line: int = None, column: int = None):
        super().__init__(line, column)
        self.name = name
    
    def accept(self, visitor):
        return visitor.visit_identifier(self)


class ArrayInitializer(ASTNode):
    """Represents an array initializer."""
    
    def __init__(self, elements: List[ASTNode], line: int = None, column: int = None):
        super().__init__(line, column)
        self.elements = elements
    
    def accept(self, visitor):
        return visitor.visit_array_initializer(self)

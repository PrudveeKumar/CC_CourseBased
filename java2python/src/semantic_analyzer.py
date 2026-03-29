"""
Semantic analyzer for Java code.
Performs type checking and semantic validation.
"""

from typing import Dict, List, Optional, Set
from src.ast_nodes import *
from src.exceptions import SemanticException


class SemanticAnalyzer:
    """
    Semantic analyzer that validates the AST.
    """
    
    def __init__(self):
        """Initialize the semantic analyzer."""
        self.symbols: Dict[str, Dict] = {}  # Symbol table
        self.scopes: List[Dict[str, Dict]] = [{}]  # Stack of scopes
        self.errors: List[str] = []
        self.current_method = None
    
    def analyze(self, ast: Program) -> bool:
        """
        Analyze the AST for semantic correctness.
        
        Args:
            ast: The Program node to analyze
            
        Returns:
            True if no errors found, False otherwise
        """
        self.errors = []
        self.scopes = [{}]
        
        try:
            self._analyze_program(ast)
            return len(self.errors) == 0
        except SemanticException as e:
            self.errors.append(str(e))
            return False
    
    def get_errors(self) -> List[str]:
        """Get list of semantic errors."""
        return self.errors
    
    # ===== Analysis Methods =====
    
    def _analyze_program(self, node: Program):
        """Analyze a program."""
        for stmt in node.statements:
            self._analyze_statement(stmt)
    
    def _analyze_statement(self, node: ASTNode):
        """Analyze a statement."""
        if isinstance(node, MethodDeclaration):
            self._analyze_method_declaration(node)
        elif isinstance(node, VariableDeclaration):
            self._analyze_variable_declaration(node)
        elif isinstance(node, IfStatement):
            self._analyze_if_statement(node)
        elif isinstance(node, WhileStatement):
            self._analyze_while_statement(node)
        elif isinstance(node, ForStatement):
            self._analyze_for_statement(node)
        elif isinstance(node, ForEachStatement):
            self._analyze_for_each_statement(node)
        elif isinstance(node, Block):
            self._analyze_block(node)
        elif isinstance(node, ExpressionStatement):
            self._analyze_expression(node.expression)
    
    def _analyze_method_declaration(self, node: MethodDeclaration):
        """Analyze a method declaration."""
        # Add method to current scope
        self._add_symbol(node.name, {'type': 'method', 'return_type': node.return_type})
        
        # Create new scope for method body
        self.scopes.append({})
        old_method = self.current_method
        self.current_method = node.name
        
        # Add parameters to scope
        for param_type, param_name in node.parameters:
            self._add_symbol(param_name, {'type': 'parameter', 'data_type': param_type})
        
        # Analyze body
        for stmt in node.body:
            self._analyze_statement(stmt)
        
        # Pop scope
        self.scopes.pop()
        self.current_method = old_method
    
    def _analyze_variable_declaration(self, node: VariableDeclaration):
        """Analyze a variable declaration."""
        # Add variable to current scope
        self._add_symbol(node.name, {'type': 'variable', 'data_type': node.var_type})
        
        # Analyze initializer if present
        if node.initializer:
            self._analyze_expression(node.initializer)
    
    def _analyze_if_statement(self, node: IfStatement):
        """Analyze an if statement."""
        # Analyze condition
        self._analyze_expression(node.condition)
        
        # Analyze branches
        self._analyze_statement(node.then_branch)
        if node.else_branch:
            self._analyze_statement(node.else_branch)
    
    def _analyze_while_statement(self, node: WhileStatement):
        """Analyze a while loop."""
        self._analyze_expression(node.condition)
        self._analyze_statement(node.body)
    
    def _analyze_for_statement(self, node: ForStatement):
        """Analyze a for loop."""
        # Create new scope for loop
        self.scopes.append({})
        
        if node.initializer:
            self._analyze_statement(node.initializer)
        if node.condition:
            self._analyze_expression(node.condition)
        if node.update:
            self._analyze_expression(node.update)
        
        self._analyze_statement(node.body)
        
        # Pop scope
        self.scopes.pop()

    def _analyze_for_each_statement(self, node: ForEachStatement):
        """Analyze a for-each loop."""
        self.scopes.append({})
        self._add_symbol(node.var_name, {'type': 'variable', 'data_type': node.var_type})
        self._analyze_expression(node.iterable)
        self._analyze_statement(node.body)
        self.scopes.pop()

    def _analyze_block(self, node: Block):
        """Analyze a block."""
        # Create new scope
        self.scopes.append({})
        
        for stmt in node.statements:
            self._analyze_statement(stmt)
        
        # Pop scope
        self.scopes.pop()
    
    def _analyze_expression(self, node: ASTNode):
        """Analyze an expression."""
        if isinstance(node, BinaryExpression):
            self._analyze_expression(node.left)
            self._analyze_expression(node.right)
        elif isinstance(node, UnaryExpression):
            self._analyze_expression(node.operand)
        elif isinstance(node, MethodCall):
            if node.receiver:
                self._analyze_expression(node.receiver)
            for arg in node.arguments:
                self._analyze_expression(arg)
        elif isinstance(node, FieldAccess):
            self._analyze_expression(node.object)
        elif isinstance(node, ArrayAccess):
            self._analyze_expression(node.array)
            self._analyze_expression(node.index)
        elif isinstance(node, Assignment):
            self._analyze_expression(node.value)
            # Check that target is assignable
            if isinstance(node.target, Identifier):
                self._check_identifier_exists(node.target.name)
        elif isinstance(node, Identifier):
            self._check_identifier_exists(node.name)
    
    def _check_identifier_exists(self, name: str):
        """Check that an identifier has been declared."""
        for scope in reversed(self.scopes):
            if name in scope:
                return
        
        # Standard library functions/classes that don't need explicit declaration
        standard_lib = {'print', 'System', 'out', 'String', 'ArrayList', 'HashMap'}
        if name not in standard_lib:
            self.errors.append(f"Undefined variable or method: {name}")
    
    def _add_symbol(self, name: str, info: Dict):
        """Add a symbol to the current scope."""
        if len(self.scopes) > 0:
            current_scope = self.scopes[-1]
            if name in current_scope:
                self.errors.append(f"Duplicate declaration: {name}")
            else:
                current_scope[name] = info

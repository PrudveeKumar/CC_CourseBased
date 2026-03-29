"""
Parser for Java code. Converts tokens to AST.
"""

from typing import List, Optional, Union
from src.token import Token, TokenType
from src.ast_nodes import *
from src.exceptions import ParserException


class Parser:
    """
    Recursive descent parser for Java code.
    """
    
    def __init__(self, tokens: List[Token]):
        """Initialize the parser with tokens."""
        self.tokens = tokens
        self.pos = 0
    
    def parse(self) -> Program:
        """
        Parse the token stream and return the AST.
        
        Returns:
            Program node representing the entire parsed code
            
        Raises:
            ParserException: If there are syntax errors
        """
        statements = []
        
        while not self._is_at_end():
            # Skip package and import statements
            if self._check(TokenType.PACKAGE):
                self._skip_statement()
            elif self._check(TokenType.IMPORT):
                self._skip_statement()
            # Handle class declarations - extract body
            elif self._check_class_declaration():
                class_body = self._parse_class_body()
                statements.extend(class_body)
            else:
                stmt = self.parse_statement()
                if stmt:
                    statements.append(stmt)
        
        return Program(statements)
    
    def _check_class_declaration(self) -> bool:
        """Check if current position is a class declaration."""
        saved_pos = self.pos
        # Skip modifiers
        while self._check_token_type(TokenType.PUBLIC, TokenType.PRIVATE, TokenType.PROTECTED,
                                      TokenType.ABSTRACT, TokenType.FINAL, TokenType.STATIC):
            self._advance()
        result = self._check(TokenType.CLASS)
        self.pos = saved_pos
        return result
    
    def _parse_class_body(self) -> List[ASTNode]:
        """Skip class header and return the parsed class body members."""
        # Skip modifiers
        while self._check_token_type(TokenType.PUBLIC, TokenType.PRIVATE, TokenType.PROTECTED,
                                      TokenType.ABSTRACT, TokenType.FINAL, TokenType.STATIC):
            self._advance()
        
        # Skip 'class' keyword
        self._consume(TokenType.CLASS, "Expected 'class'")
        
        # Skip class name
        self._consume(TokenType.IDENTIFIER, "Expected class name")
        
        # Skip extends and implements clauses
        while not self._check(TokenType.LBRACE) and not self._is_at_end():
            self._advance()
        
        # Parse class body
        self._consume(TokenType.LBRACE, "Expected '{' to start class body")
        
        statements = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            # Skip stray semicolons
            if self._check(TokenType.SEMICOLON):
                self._advance()
                continue
            stmt = self.parse_statement()
            if stmt and not isinstance(stmt, Empty):
                statements.append(stmt)
        
        self._consume(TokenType.RBRACE, "Expected '}' to end class body")
        return statements
    
    # ===== Statement Parsing =====
    
    def parse_statement(self) -> Optional[ASTNode]:
        """Parse a statement."""
        # Variable declaration
        if self._is_type():
            return self.parse_variable_declaration()
        
        # Method declaration
        if self._check_method_declaration():
            return self.parse_method_declaration()
        
        # Block
        if self._check(TokenType.LBRACE):
            return self.parse_block()
        
        # If statement
        if self._match(TokenType.IF):
            return self.parse_if_statement()
        
        # While loop
        if self._match(TokenType.WHILE):
            return self.parse_while_statement()
        
        # Do-while loop
        if self._match(TokenType.DO):
            return self.parse_do_while_statement()
        
        # For loop
        if self._match(TokenType.FOR):
            return self.parse_for_statement()
        
        # Return statement
        if self._match(TokenType.RETURN):
            return self.parse_return_statement()
        
        # Break statement
        if self._match(TokenType.BREAK):
            return self.parse_break_statement()
        
        # Continue statement
        if self._match(TokenType.CONTINUE):
            return self.parse_continue_statement()
        
        # Expression statement
        if not self._check(TokenType.RBRACE) and not self._is_at_end():
            return self.parse_expression_statement()
        
        return Empty()
    
    def parse_variable_declaration(self) -> VariableDeclaration:
        """Parse a variable declaration."""
        line, col = self._peek().line, self._peek().column
        var_type = self.parse_type()
        name = self._consume(TokenType.IDENTIFIER, "Expected variable name").value
        
        initializer = None
        if self._match(TokenType.ASSIGN):
            initializer = self.parse_assignment_expression()
        
        self._consume(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        
        return VariableDeclaration(var_type, name, initializer, line, col)
    
    def parse_method_declaration(self) -> MethodDeclaration:
        """Parse a method declaration."""
        line, col = self._peek().line, self._peek().column
        modifiers = self.parse_modifiers()
        
        return_type = self.parse_type()
        name = self._consume(TokenType.IDENTIFIER, "Expected method name").value
        
        self._consume(TokenType.LPAREN, "Expected '(' after method name")
        parameters = self.parse_parameter_list()
        self._consume(TokenType.RPAREN, "Expected ')' after parameters")
        
        body = self.parse_block()
        
        return MethodDeclaration(return_type, name, parameters, body.statements, modifiers, line, col)
    
    def parse_block(self) -> Block:
        """Parse a block of statements."""
        line, col = self._peek().line, self._peek().column
        self._consume(TokenType.LBRACE, "Expected '{'")
        
        statements = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            stmt = self.parse_statement()
            if stmt and not isinstance(stmt, Empty):
                statements.append(stmt)
        
        self._consume(TokenType.RBRACE, "Expected '}'")
        
        return Block(statements, line, col)
    
    def parse_if_statement(self) -> IfStatement:
        """Parse an if/else statement."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        
        self._consume(TokenType.LPAREN, "Expected '(' after 'if'")
        condition = self.parse_expression()
        self._consume(TokenType.RPAREN, "Expected ')' after if condition")
        
        then_branch = self.parse_statement()
        else_branch = None
        
        if self._match(TokenType.ELSE):
            else_branch = self.parse_statement()
        
        return IfStatement(condition, then_branch, else_branch, line, col)
    
    def parse_while_statement(self) -> WhileStatement:
        """Parse a while loop."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        
        self._consume(TokenType.LPAREN, "Expected '(' after 'while'")
        condition = self.parse_expression()
        self._consume(TokenType.RPAREN, "Expected ')' after while condition")
        
        body = self.parse_statement()
        
        return WhileStatement(condition, body, line, col)
    
    def parse_do_while_statement(self) -> DoWhileStatement:
        """Parse a do-while loop."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        
        body = self.parse_statement()
        
        self._consume(TokenType.WHILE, "Expected 'while' after do body")
        self._consume(TokenType.LPAREN, "Expected '(' after 'while'")
        condition = self.parse_expression()
        self._consume(TokenType.RPAREN, "Expected ')' after while condition")
        self._consume(TokenType.SEMICOLON, "Expected ';' after do-while")
        
        return DoWhileStatement(body, condition, line, col)
    
    def parse_for_statement(self) -> ForStatement:
        """Parse a for loop (classic or for-each)."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column

        self._consume(TokenType.LPAREN, "Expected '(' after 'for'")

        # Detect for-each: for (Type varName : iterable)
        if self._is_type() and self._peek_is_for_each():
            return self._parse_for_each_statement(line, col)

        # Parse initializer
        initializer = None
        if not self._check(TokenType.SEMICOLON):
            if self._is_type():
                initializer = self.parse_variable_declaration()
                if initializer and isinstance(initializer, VariableDeclaration):
                    # Remove the semicolon consumption from variable declaration
                    pass
            else:
                initializer = self.parse_expression()
                self._consume(TokenType.SEMICOLON, "Expected ';' after for initializer")
        else:
            self._consume(TokenType.SEMICOLON, "Expected ';' after for initializer")
        
        # Parse condition
        condition = None
        if not self._check(TokenType.SEMICOLON):
            condition = self.parse_expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after for condition")
        
        # Parse update
        update = None
        if not self._check(TokenType.RPAREN):
            update = self.parse_expression()
        self._consume(TokenType.RPAREN, "Expected ')' after for clauses")
        
        body = self.parse_statement()
        
        return ForStatement(initializer, condition, update, body, line, col)

    def _peek_is_for_each(self) -> bool:
        """Look ahead from current pos to see if this is a for-each: Type varName :"""
        saved = self.pos
        try:
            # Consume type (possibly 'int', 'String', or identifier), optional []
            if self._check_token_type(TokenType.INT, TokenType.LONG, TokenType.DOUBLE,
                                       TokenType.FLOAT, TokenType.CHAR, TokenType.BOOLEAN,
                                       TokenType.IDENTIFIER):
                self._advance()
            else:
                return False
            # Optional array brackets
            if self._check(TokenType.LBRACKET):
                self._advance()
                if self._check(TokenType.RBRACKET):
                    self._advance()
            # Variable name
            if self._check(TokenType.IDENTIFIER):
                self._advance()
                return self._check(TokenType.COLON)
            return False
        finally:
            self.pos = saved

    def _parse_for_each_statement(self, line: int, col: int) -> 'ForEachStatement':
        """Parse an enhanced for-each loop body (( already consumed)."""
        # Parse the element type
        var_type = self._peek().value
        self._advance()
        if self._check(TokenType.LBRACKET):
            self._advance()
            self._consume(TokenType.RBRACKET, "Expected ']'")
            var_type += "[]"
        # Variable name
        var_name = self._consume(TokenType.IDENTIFIER, "Expected variable name in for-each").value
        # Colon
        self._consume(TokenType.COLON, "Expected ':' in for-each")
        # Iterable expression
        iterable = self.parse_expression()
        self._consume(TokenType.RPAREN, "Expected ')' after for-each")
        body = self.parse_statement()
        return ForEachStatement(var_type, var_name, iterable, body, line, col)

    def parse_return_statement(self):
        """Parse a return statement."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        
        value = None
        if not self._check(TokenType.SEMICOLON):
            value = self.parse_expression()
        
        self._consume(TokenType.SEMICOLON, "Expected ';' after return statement")
        
        return ReturnStatement(value, line, col)
    
    def parse_break_statement(self) -> BreakStatement:
        """Parse a break statement."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        self._consume(TokenType.SEMICOLON, "Expected ';' after break")
        return BreakStatement(None, line, col)
    
    def parse_continue_statement(self) -> ContinueStatement:
        """Parse a continue statement."""
        line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
        self._consume(TokenType.SEMICOLON, "Expected ';' after continue")
        return ContinueStatement(None, line, col)

    def parse_expression_statement(self) -> ExpressionStatement:
        """Parse an expression statement."""
        line, col = self._peek().line, self._peek().column
        expr = self.parse_expression()
        self._consume(TokenType.SEMICOLON, "Expected ';' after expression")
        return ExpressionStatement(expr, line, col)
    
    # ===== Expression Parsing =====
    
    def parse_expression(self) -> ASTNode:
        """Parse an expression (includes assignment)."""
        return self.parse_assignment_expression()
    
    def parse_ternary_expression(self) -> ASTNode:
        """Parse a ternary conditional expression."""
        expr = self.parse_logical_or_expression()
        
        if self._match(TokenType.QUESTION):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            true_expr = self.parse_expression()
            self._consume(TokenType.COLON, "Expected ':' in ternary expression")
            false_expr = self.parse_expression()
            return ConditionalExpression(expr, true_expr, false_expr, line, col)
        
        return expr
    
    def parse_assignment_expression(self) -> ASTNode:
        """Parse an assignment expression."""
        expr = self.parse_ternary_expression()
        
        if self._check_assignment_operator():
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            value = self.parse_assignment_expression()
            return Assignment(expr, value, op, line, col)
        
        return expr
    
    def parse_logical_or_expression(self) -> ASTNode:
        """Parse a logical OR expression."""
        left = self.parse_logical_and_expression()
        
        while self._match(TokenType.OR):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            op = self.tokens[self.pos - 1].value
            right = self.parse_logical_and_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_logical_and_expression(self) -> ASTNode:
        """Parse a logical AND expression."""
        left = self.parse_bitwise_or_expression()
        
        while self._match(TokenType.AND):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            op = self.tokens[self.pos - 1].value
            right = self.parse_bitwise_or_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_bitwise_or_expression(self) -> ASTNode:
        """Parse a bitwise OR expression."""
        left = self.parse_bitwise_xor_expression()
        
        while self._match(TokenType.BIT_OR):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            op = self.tokens[self.pos - 1].value
            right = self.parse_bitwise_xor_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_bitwise_xor_expression(self) -> ASTNode:
        """Parse a bitwise XOR expression."""
        left = self.parse_bitwise_and_expression()
        
        while self._match(TokenType.BIT_XOR):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            op = self.tokens[self.pos - 1].value
            right = self.parse_bitwise_and_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_bitwise_and_expression(self) -> ASTNode:
        """Parse a bitwise AND expression."""
        left = self.parse_equality_expression()
        
        while self._match(TokenType.BIT_AND):
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            op = self.tokens[self.pos - 1].value
            right = self.parse_equality_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_equality_expression(self) -> ASTNode:
        """Parse an equality expression (==, !=)."""
        left = self.parse_relational_expression()
        
        while self._check_token_type(TokenType.EQ, TokenType.NE):
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            right = self.parse_relational_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_relational_expression(self) -> ASTNode:
        """Parse a relational expression (<, >, <=, >=)."""
        left = self.parse_shift_expression()
        
        while self._check_token_type(TokenType.LT, TokenType.GT, TokenType.LE, TokenType.GE):
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            right = self.parse_shift_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_shift_expression(self) -> ASTNode:
        """Parse a shift expression (<<, >>, >>>)."""
        left = self.parse_additive_expression()
        
        while self._check_token_type(TokenType.LEFT_SHIFT, TokenType.RIGHT_SHIFT, TokenType.UNSIGNED_SHIFT):
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            right = self.parse_additive_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_additive_expression(self) -> ASTNode:
        """Parse addition and subtraction."""
        left = self.parse_multiplicative_expression()
        
        while self._check_token_type(TokenType.PLUS, TokenType.MINUS):
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            right = self.parse_multiplicative_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_multiplicative_expression(self) -> ASTNode:
        """Parse multiplication, division, and modulo."""
        left = self.parse_unary_expression()
        
        while self._check_token_type(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            op = self._advance().value
            line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
            right = self.parse_unary_expression()
            left = BinaryExpression(left, op, right, line, col)
        
        return left
    
    def parse_unary_expression(self) -> ASTNode:
        """Parse unary expressi ons (++, --, !, ~, +, -)."""
        line, col = self._peek().line, self._peek().column
        
        if self._match(TokenType.INCREMENT):
            operand = self.parse_unary_expression()
            return UnaryExpression('++', operand, True, line, col)
        
        if self._match(TokenType.DECREMENT):
            operand = self.parse_unary_expression()
            return UnaryExpression('--', operand, True, line, col)
        
        if self._match(TokenType.NOT):
            op = self.tokens[self.pos - 1].value
            operand = self.parse_unary_expression()
            return UnaryExpression(op, operand, True, line, col)
        
        if self._match(TokenType.BIT_NOT):
            op = self.tokens[self.pos - 1].value
            operand = self.parse_unary_expression()
            return UnaryExpression(op, operand, True, line, col)
        
        if self._match(TokenType.PLUS, TokenType.MINUS):
            op = self.tokens[self.pos - 1].value
            operand = self.parse_unary_expression()
            return UnaryExpression(op, operand, True, line, col)
        
        return self.parse_postfix_expression()
    
    def parse_postfix_expression(self) -> ASTNode:
        """Parse postfix expressions (++, --, method calls, field access)."""
        expr = self.parse_primary_expression()
        
        while True:
            if self._match(TokenType.INCREMENT):
                line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
                expr = UnaryExpression('++', expr, False, line, col)
            elif self._match(TokenType.DECREMENT):
                line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
                expr = UnaryExpression('--', expr, False, line, col)
            elif self._match(TokenType.DOT):
                line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
                
                # Could be field access or method call
                if self._check(TokenType.IDENTIFIER):
                    name = self._advance().value
                    
                    if self._match(TokenType.LPAREN):
                        arguments = self.parse_argument_list()
                        self._consume(TokenType.RPAREN, "Expected ')' after arguments")
                        expr = MethodCall(expr, name, arguments, line, col)
                    else:
                        expr = FieldAccess(expr, name, line, col)
                else:
                    raise ParserException("Expected identifier after '.'", line, col)
            elif self._match(TokenType.LBRACKET):
                line, col = self.tokens[self.pos - 1].line, self.tokens[self.pos - 1].column
                index = self.parse_expression()
                self._consume(TokenType.RBRACKET, "Expected ']' after array index")
                expr = ArrayAccess(expr, index, line, col)
            elif self._check(TokenType.LPAREN) and isinstance(expr, Identifier):
                # Method call without receiver (static or implicit this)
                line, col = self._peek().line, self._peek().column
                self._advance()
                arguments = self.parse_argument_list()
                self._consume(TokenType.RPAREN, "Expected ')' after arguments")
                expr = MethodCall(None, expr.name, arguments, line, col)
            else:
                break
        
        return expr
    
    def parse_primary_expression(self) -> ASTNode:
        """Parse primary expressions (literals, identifiers, parenthesized expressions)."""
        line, col = self._peek().line, self._peek().column
        
        # Integer literal
        if self._match(TokenType.INTEGER_LITERAL):
            value = self.tokens[self.pos - 1].value
            return IntegerLiteral(value, line, col)
        
        # Floating-point literal
        if self._match(TokenType.FLOATING_LITERAL):
            value = self.tokens[self.pos - 1].value
            return FloatLiteral(value, line, col)
        
        # String literal
        if self._match(TokenType.STRING_LITERAL):
            value = self.tokens[self.pos - 1].value
            return StringLiteral(value, line, col)
        
        # Character literal
        if self._match(TokenType.CHARACTER_LITERAL):
            value = self.tokens[self.pos - 1].value
            return CharacterLiteral(value, line, col)
        
        # Boolean literals
        if self._match(TokenType.TRUE):
            return BooleanLiteral(True, line, col)
        
        if self._match(TokenType.FALSE):
            return BooleanLiteral(False, line, col)
        
        # Null literal
        if self._match(TokenType.NULL):
            return NullLiteral(line, col)
        
        # Identifier or method call
        if self._match(TokenType.IDENTIFIER):
            name = self.tokens[self.pos - 1].value
            return Identifier(name, line, col)
        
        # New expression
        if self._match(TokenType.NEW):
            class_name = self._consume(TokenType.IDENTIFIER, "Expected class name after 'new'").value
            self._consume(TokenType.LPAREN, "Expected '(' after class name")
            arguments = self.parse_argument_list()
            self._consume(TokenType.RPAREN, "Expected ')' after arguments")
            return NewExpression(class_name, arguments, line, col)
        
        # Cast expression
        if self._check(TokenType.LPAREN):
            # Look ahead to see if this is a cast
            saved_pos = self.pos
            self._advance()
            
            if self._is_type() and self._peek_ahead_for_cast():
                self.pos = saved_pos
                self._advance()  # Consume (
                target_type = self.parse_type()
                self._consume(TokenType.RPAREN, "Expected ')' after cast type")
                expr = self.parse_unary_expression()
                return CastExpression(target_type, expr, line, col)
            else:
                self.pos = saved_pos
        
        # Parenthesized expression
        if self._match(TokenType.LPAREN):
            expr = self.parse_expression()
            self._consume(TokenType.RPAREN, "Expected ')' after expression")
            return expr
        
        raise ParserException(f"Unexpected token: {self._peek()}", line, col)
    
    # ===== Helper Methods =====
    
    def parse_type(self) -> str:
        """Parse a type."""
        type_token = self._consume_type("Expected type")
        base_type = type_token.value
        
        # Handle array types
        while self._match(TokenType.LBRACKET):
            self._consume(TokenType.RBRACKET, "Expected ']'")
            base_type += "[]"
        
        return base_type
    
    def parse_modifiers(self) -> List[str]:
        """Parse method modifiers."""
        modifiers = []
        while self._check_token_type(TokenType.PUBLIC, TokenType.PRIVATE, TokenType.PROTECTED,
                                      TokenType.STATIC, TokenType.FINAL, TokenType.ABSTRACT):
            modifiers.append(self._advance().value)
        return modifiers
    
    def parse_parameter_list(self) -> List[tuple]:
        """Parse a parameter list."""
        parameters = []
        
        while not self._check(TokenType.RPAREN):
            param_type = self.parse_type()
            param_name = self._consume(TokenType.IDENTIFIER, "Expected parameter name").value
            parameters.append((param_type, param_name))
            
            if not self._match(TokenType.COMMA):
                break
        
        return parameters
    
    def parse_argument_list(self) -> List[ASTNode]:
        """Parse an argument list."""
        arguments = []
        
        while not self._check(TokenType.RPAREN):
            arguments.append(self.parse_assignment_expression())
            if not self._match(TokenType.COMMA):
                break
        
        return arguments
    
    def _skip_statement(self):
        """Skip a statement (used for package and import)."""
        while not self._check(TokenType.SEMICOLON) and not self._is_at_end():
            self._advance()
        if self._match(TokenType.SEMICOLON):
            pass
    
    def _is_type(self) -> bool:
        """Check if the current token is a type keyword."""
        return self._check_token_type(
            TokenType.INT, TokenType.DOUBLE, TokenType.FLOAT, TokenType.BOOLEAN,
            TokenType.BYTE, TokenType.SHORT, TokenType.LONG, TokenType.CHAR,
            TokenType.VOID
        ) or (self._check(TokenType.IDENTIFIER) and self._is_custom_type())
    
    def _is_custom_type(self) -> bool:
        """Check if identifier is a custom type by looking ahead."""
        if self.pos >= len(self.tokens):
            return False
        curr = self.tokens[self.pos]
        if curr.type != TokenType.IDENTIFIER:
            return False
        # Look ahead: after the type name (and optional []) must come an IDENTIFIER
        # which is the variable or method name
        lookahead = self.pos + 1
        # Skip array brackets
        while (lookahead + 1 < len(self.tokens) and
               self.tokens[lookahead].type == TokenType.LBRACKET and
               self.tokens[lookahead + 1].type == TokenType.RBRACKET):
            lookahead += 2
        # The next meaningful token must be an IDENTIFIER (variable/method name)
        if lookahead < len(self.tokens):
            return self.tokens[lookahead].type == TokenType.IDENTIFIER
        return False
    
    def _check_method_declaration(self) -> bool:
        """Check if the current position starts a method declaration."""
        saved_pos = self.pos
        
        # Skip modifiers
        while self._check_token_type(TokenType.PUBLIC, TokenType.PRIVATE, TokenType.PROTECTED,
                                      TokenType.STATIC, TokenType.FINAL, TokenType.ABSTRACT):
            self._advance()
        
        # Check for type
        is_method = self._is_type()
        
        if is_method:
            self._advance()  # Skip type
            # Check for identifier followed by (
            is_method = self._check(TokenType.IDENTIFIER) and self._peek_ahead_for_method()
        
        self.pos = saved_pos
        return is_method
    
    def _peek_ahead_for_method(self) -> bool:
        """Check if the next tokens match method pattern."""
        if not self._check(TokenType.IDENTIFIER):
            return False
        saved_pos = self.pos
        self._advance()  # Skip identifier
        result = self._check(TokenType.LPAREN)
        self.pos = saved_pos
        return result
    
    def _peek_ahead_for_cast(self) -> bool:
        """Check if we're looking at a cast expression."""
        saved_pos = self.pos
        result = self._check(TokenType.RPAREN)
        self.pos = saved_pos
        return result
    
    def _check_assignment_operator(self) -> bool:
        """Check if the current token is an assignment operator."""
        return self._check_token_type(
            TokenType.ASSIGN, TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN,
            TokenType.MULTIPLY_ASSIGN, TokenType.DIVIDE_ASSIGN, TokenType.MODULO_ASSIGN
        )
    
    def _check_token_type(self, *types: TokenType) -> bool:
        """Check if current token matches any of the given types."""
        if self._is_at_end():
            return False
        return self._peek().type in types
    
    def _check(self, token_type: TokenType) -> bool:
        """Check if current token matches the given type."""
        if self._is_at_end():
            return False
        return self._peek().type == token_type
    
    def _match(self, *types: TokenType) -> bool:
        """Check and consume if current token matches any given type."""
        for token_type in types:
            if self._check(token_type):
                self._advance()
                return True
        return False
    
    def _advance(self) -> Token:
        """Consume and return current token."""
        if not self._is_at_end():
            self.pos += 1
        return self._previous()
    
    def _is_at_end(self) -> bool:
        """Check if we're at the end of tokens."""
        return self.pos >= len(self.tokens) or self._peek().type == TokenType.EOF
    
    def _peek(self) -> Token:
        """Return current token without consuming."""
        if self.pos >= len(self.tokens):
            return self.tokens[-1]  # Return EOF
        return self.tokens[self.pos]
    
    def _previous(self) -> Token:
        """Return previous token."""
        return self.tokens[self.pos - 1]
    
    def _consume(self, token_type: TokenType, message: str) -> Token:
        """Consume a token of the expected type or raise error."""
        if self._check(token_type):
            return self._advance()
        
        current = self._peek()
        raise ParserException(message, current.line, current.column)
    
    def _consume_type(self, message: str) -> Token:
        """Consume a type token."""
        if self._is_type():
            return self._advance()
        current = self._peek()
        raise ParserException(message, current.line, current.column)

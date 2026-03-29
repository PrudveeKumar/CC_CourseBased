"""
Code generator that converts AST to Python code.
"""

from typing import List, Set
from src.ast_nodes import *


class PythonCodeGenerator:
    """
    Visitor class that generates Python code from an AST.
    """

    def __init__(self):
        """Initialize the code generator."""
        self.lines: List[str] = []
        self.indent_level = 0
        self.indent_string = "    "
        self.imports: Set[str] = set()

    def generate(self, ast: Program) -> str:
        """
        Generate Python code from the AST.

        Args:
            ast: The Program node to generate from

        Returns:
            Generated Python code as a string
        """
        self.lines = []
        self.imports = set()
        self.indent_level = 0

        ast.accept(self)

        if self.imports:
            return self._build_imports() + "\n\n" + "\n".join(self.lines)
        return "\n".join(self.lines)

    # ===== Visitor Methods =====

    def _strip_outer_parens(self, s: str) -> str:
        """Remove one layer of outer parentheses if they wrap the whole expression."""
        if not s or len(s) < 2 or s[0] != "(" or s[-1] != ")":
            return s
        depth = 0
        for i, ch in enumerate(s[:-1]):
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if depth == 0:
                return s
        return s[1:-1]

    def _emit_block_or_stmt(self, branch):
        if isinstance(branch, Block):
            for stmt in branch.statements:
                stmt.accept(self)
        else:
            branch.accept(self)

    def visit_program(self, node: Program):
        has_main = any(isinstance(stmt, MethodDeclaration) and stmt.name == "main" for stmt in node.statements)
        if has_main:
            self.imports.add("sys")

        for stmt in node.statements:
            stmt.accept(self)

        if has_main:
            self._append("")
            self._append("if __name__ == '__main__':")
            self.indent_level += 1
            self._append("main(sys.argv[1:])")
            self.indent_level -= 1

    def visit_method_declaration(self, node: MethodDeclaration):
        params_str = ", ".join(name for _, name in node.parameters)
        self._append(f"def {node.name}({params_str}):")
        self.indent_level += 1

        if node.body:
            for stmt in node.body:
                stmt.accept(self)
        else:
            self._append("pass")

        self.indent_level -= 1
        self._append("")

    def visit_variable_declaration(self, node: VariableDeclaration):
        if node.initializer:
            value = self._strip_outer_parens(node.initializer.accept(self))
            self._append(f"{node.name} = {value}")
        else:
            self._append(f"{node.name} = None")

    def visit_block(self, node: Block):
        for stmt in node.statements:
            stmt.accept(self)

    def visit_if_statement(self, node: IfStatement):
        condition = self._strip_outer_parens(node.condition.accept(self))
        self._append(f"if {condition}:")
        self.indent_level += 1
        self._emit_block_or_stmt(node.then_branch)
        self.indent_level -= 1

        if node.else_branch:
            if isinstance(node.else_branch, IfStatement):
                self._emit_elif(node.else_branch)
            else:
                self._append("else:")
                self.indent_level += 1
                self._emit_block_or_stmt(node.else_branch)
                self.indent_level -= 1

    def _emit_elif(self, node: IfStatement):
        condition = self._strip_outer_parens(node.condition.accept(self))
        self._append(f"elif {condition}:")
        self.indent_level += 1
        self._emit_block_or_stmt(node.then_branch)
        self.indent_level -= 1

        if node.else_branch:
            if isinstance(node.else_branch, IfStatement):
                self._emit_elif(node.else_branch)
            else:
                self._append("else:")
                self.indent_level += 1
                self._emit_block_or_stmt(node.else_branch)
                self.indent_level -= 1

    def visit_while_statement(self, node: WhileStatement):
        condition = self._strip_outer_parens(node.condition.accept(self))
        self._append(f"while {condition}:")
        self.indent_level += 1

        if isinstance(node.body, Block):
            for stmt in node.body.statements:
                stmt.accept(self)
        else:
            node.body.accept(self)

        self.indent_level -= 1

    def visit_do_while_statement(self, node: DoWhileStatement):
        self._append("_executed_once = False")
        condition = self._strip_outer_parens(node.condition.accept(self))
        self._append(f"while not _executed_once or {condition}:")
        self.indent_level += 1
        self._append("_executed_once = True")

        if isinstance(node.body, Block):
            for stmt in node.body.statements:
                stmt.accept(self)
        else:
            node.body.accept(self)

        self.indent_level -= 1

    def visit_for_statement(self, node: ForStatement):
        if node.initializer:
            node.initializer.accept(self)

        if node.condition or node.update:
            condition = "True"
            if node.condition:
                condition = self._strip_outer_parens(node.condition.accept(self))

            self._append(f"while {condition}:")
            self.indent_level += 1

            if isinstance(node.body, Block):
                for stmt in node.body.statements:
                    stmt.accept(self)
            else:
                node.body.accept(self)

            if node.update:
                if isinstance(node.update, Assignment):
                    self.visit_assignment_statement(node.update)
                elif isinstance(node.update, UnaryExpression) and node.update.operator in ["++", "--"]:
                    operand = node.update.operand.accept(self)
                    if node.update.operator == "++":
                        self._append(f"{operand} += 1")
                    else:
                        self._append(f"{operand} -= 1")
                else:
                    result = node.update.accept(self)
                    if result:
                        self._append(str(result))

            self.indent_level -= 1
        else:
            self._append("while True:")
            self.indent_level += 1
            if isinstance(node.body, Block):
                for stmt in node.body.statements:
                    stmt.accept(self)
            else:
                node.body.accept(self)
            self.indent_level -= 1

    def visit_for_each_statement(self, node: ForEachStatement):
        iterable = node.iterable.accept(self)
        self._append(f"for {node.var_name} in {iterable}:")
        self.indent_level += 1
        if isinstance(node.body, Block):
            for stmt in node.body.statements:
                stmt.accept(self)
        else:
            node.body.accept(self)
        self.indent_level -= 1

    def visit_return_statement(self, node: ReturnStatement):
        if node.value:
            value = self._strip_outer_parens(node.value.accept(self))
            self._append(f"return {value}")
        else:
            self._append("return")

    def visit_break_statement(self, node: BreakStatement):
        self._append("break")

    def visit_continue_statement(self, node: ContinueStatement):
        self._append("continue")

    def visit_expression_statement(self, node: ExpressionStatement):
        if isinstance(node.expression, Assignment):
            self.visit_assignment_statement(node.expression)
        elif isinstance(node.expression, UnaryExpression) and node.expression.operator in ["++", "--"]:
            operand = node.expression.operand.accept(self)
            if node.expression.operator == "++":
                self._append(f"{operand} += 1")
            else:
                self._append(f"{operand} -= 1")
        else:
            expr = node.expression.accept(self)
            if expr:
                self._append(str(expr))

    def visit_empty(self, node: Empty):
        pass

    def visit_binary_expression(self, node: BinaryExpression) -> str:
        left_node = node.left
        right_node = node.right
        left = node.left.accept(self)
        right = node.right.accept(self)

        # String concatenation: wrap non-string sides with str()
        if node.operator == "+":
            left_is_str = isinstance(left_node, StringLiteral)
            right_is_str = isinstance(right_node, StringLiteral)
            if left_is_str or right_is_str:
                if left_is_str and not right_is_str:
                    right = f"str({right})"
                elif right_is_str and not left_is_str:
                    left = f"str({left})"
                return f"({left} + {right})"

        op_map = {
            "==": "==",
            "!=": "!=",
            "<": "<",
            ">": ">",
            "<=": "<=",
            ">=": ">=",
            "+": "+",
            "-": "-",
            "*": "*",
            "/": "//",
            "%": "%",
            "&&": "and",
            "||": "or",
            "&": "&",
            "|": "|",
            "^": "^",
            "<<": "<<",
            ">>": ">>",
            ">>>": ">>",
        }

        # Float division: if either operand is a float literal, use true division
        if node.operator == "/":
            if isinstance(left_node, FloatLiteral) or isinstance(right_node, FloatLiteral):
                return f"({left} / {right})"

        py_op = op_map.get(node.operator, node.operator)
        return f"({left} {py_op} {right})"

    def visit_unary_expression(self, node: UnaryExpression) -> str:
        operand = node.operand.accept(self)

        if node.operator in ["++", "--"]:
            return operand

        op_map = {
            "!": "not ",
            "~": "~",
            "+": "+",
            "-": "-",
        }
        op = op_map.get(node.operator, node.operator)
        return f"({op}{operand})"

    def visit_assignment(self, node: Assignment) -> str:
        target = node.target.accept(self)
        value = self._strip_outer_parens(node.value.accept(self))

        if node.operator == "=":
            return f"{target} = {value}"

        op_map = {
            "+=": "+",
            "-=": "-",
            "*=": "*",
            "/=": "//",
            "%=": "%",
        }
        op = op_map.get(node.operator, "+")
        return f"{target} = {target} {op} {value}"

    def visit_assignment_statement(self, node: Assignment):
        self._append(self.visit_assignment(node))

    def visit_field_access(self, node: FieldAccess) -> str:
        obj = node.object.accept(self)
        return f"{obj}.{node.field}"

    def visit_method_call(self, node: MethodCall) -> str:
        args = [arg.accept(self) for arg in node.arguments]
        args_str = ", ".join(args)

        if node.receiver is None:
            if node.name in ("println", "print"):
                return f"print({args_str})"
            return f"{node.name}({args_str})"

        receiver = node.receiver.accept(self)

        if isinstance(node.receiver, FieldAccess):
            if isinstance(node.receiver.object, Identifier):
                if node.receiver.object.name == "System" and node.receiver.field == "out":
                    if node.name in ("println", "print"):
                        self._append(f"print({args_str})")
                        return None

        if node.name == "length" and not node.arguments:
            return f"len({receiver})"

        if node.name == "charAt" and len(node.arguments) == 1:
            return f"{receiver}[{args_str}]"

        if node.name == "substring":
            if len(node.arguments) == 1:
                return f"{receiver}[{args_str}:]"
            if len(node.arguments) == 2:
                start = node.arguments[0].accept(self)
                end = node.arguments[1].accept(self)
                return f"{receiver}[{start}:{end}]"

        if node.name == "toUpperCase" and not node.arguments:
            return f"{receiver}.upper()"
        if node.name == "toLowerCase" and not node.arguments:
            return f"{receiver}.lower()"

        if node.name == "contains" and len(node.arguments) == 1:
            return f"({args_str} in {receiver})"

        if isinstance(node.receiver, Identifier) and node.receiver.name == "Math":
            math_map = {
                "max": "max",
                "min": "min",
                "abs": "abs",
                "pow": "pow",
                "sqrt": "math.sqrt",
                "floor": "math.floor",
                "ceil": "math.ceil",
                "round": "round",
                "log": "math.log",
                "log10": "math.log10",
            }
            if node.name in math_map:
                mapped = math_map[node.name]
                if mapped.startswith("math."):
                    self.imports.add("math")
                return f"{mapped}({args_str})"

        if isinstance(node.receiver, Identifier):
            if node.receiver.name == "Integer":
                if node.name == "parseInt":
                    return f"int({args_str})"
                if node.name == "toString":
                    return f"str({args_str})"
            if node.receiver.name == "Double":
                if node.name == "parseDouble":
                    return f"float({args_str})"
            if node.receiver.name == "String":
                if node.name == "valueOf":
                    return f"str({args_str})"

        return f"{receiver}.{node.name}({args_str})"

    def visit_array_access(self, node: ArrayAccess) -> str:
        array = node.array.accept(self)
        index = node.index.accept(self)
        return f"{array}[{index}]"

    def visit_new_expression(self, node: NewExpression) -> str:
        args = [arg.accept(self) for arg in node.arguments]
        args_str = ", ".join(args)

        if node.class_name == "ArrayList":
            return "[]"
        if node.class_name == "HashMap":
            return "{}"
        return f"{node.class_name}({args_str})"

    def visit_cast_expression(self, node: CastExpression) -> str:
        expr = node.expression.accept(self)
        type_map = {
            "int": "int",
            "double": "float",
            "float": "float",
            "boolean": "bool",
            "String": "str",
            "char": "str",
        }
        py_type = type_map.get(node.target_type, "object")
        return f"{py_type}({expr})"

    def visit_conditional_expression(self, node: ConditionalExpression) -> str:
        condition = node.condition.accept(self)
        true_expr = node.true_expr.accept(self)
        false_expr = node.false_expr.accept(self)
        return f"({true_expr} if {condition} else {false_expr})"

    def visit_integer_literal(self, node: IntegerLiteral) -> str:
        return str(node.value)

    def visit_float_literal(self, node: FloatLiteral) -> str:
        return str(node.value)

    def visit_string_literal(self, node: StringLiteral) -> str:
        escaped = node.value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'

    def visit_character_literal(self, node: CharacterLiteral) -> str:
        return f"'{node.value}'"

    def visit_boolean_literal(self, node: BooleanLiteral) -> str:
        return "True" if node.value else "False"

    def visit_null_literal(self, node: NullLiteral) -> str:
        return "None"

    def visit_identifier(self, node: Identifier) -> str:
        return node.name

    def visit_array_initializer(self, node: ArrayInitializer) -> str:
        elements = [elem.accept(self) for elem in node.elements]
        return f"[{', '.join(elements)}]"

    # ===== Helper Methods =====

    def _append(self, line: str):
        if line.strip():
            self.lines.append(self.indent_string * self.indent_level + line)
        else:
            self.lines.append("")

    def _build_imports(self) -> str:
        return "\n".join(f"import {imp}" for imp in sorted(self.imports))

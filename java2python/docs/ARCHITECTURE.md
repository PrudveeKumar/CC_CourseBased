# Architecture Overview

## System Design

The Java to Python Translator follows a classic compiler architecture with four main phases:

```
┌─────────────────────────────────────────────────────┐
│           Java Source Code (input)                   │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│     PHASE 1: LEXICAL ANALYSIS (Lexer)               │
│  Converts source code into tokens                   │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│  PHASE 2: SYNTAX ANALYSIS (Parser)                  │
│  Builds Abstract Syntax Tree (AST)                  │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│  PHASE 3: SEMANTIC ANALYSIS                         │
│  Validates semantic correctness                     │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│  PHASE 4: CODE GENERATION (Code Generator)          │
│  Translates AST to Python source code               │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│       Python Source Code (output)                    │
└─────────────────────────────────────────────────────┘
```

## Component Details

### 1. Lexical Analysis (Lexer)

**File:** `src/lexer.py`

#### Purpose
Convert raw source code characters into a stream of meaningful tokens.

#### Key Methods
- `tokenize()` - Main entry point
- `_read_string()` - Handle string literals
- `_read_number()` - Handle numeric literals
- `_read_identifier()` - Handle identifiers and keywords
- `_read_operator()` - Handle operators and delimiters

#### Token Types
- Keywords: `public`, `static`, `int`, `if`, `for`, etc.
- Literals: `INTEGER_LITERAL`, `FLOATING_LITERAL`, `STRING_LITERAL`
- Identifiers: Variable/function names
- Operators: `+`, `-`, `*`, `/`, `==`, etc.
- Delimiters: `(`, `)`, `{`, `}`, `;`, etc.

#### Complexity
- Time: O(n) where n = input length
- Space: O(m) where m = number of tokens

### 2. Token Definition

**File:** `src/token.py`

#### Components
- `TokenType` enum - Defines all possible token types
- `Token` class - Represents a single token with type, value, line, column

#### Features
- Line and column tracking for error reporting
- String representation for debugging
- Equality comparison

### 3. AST Node Definition

**File:** `src/ast_nodes.py`

#### Design Pattern
All AST nodes inherit from `ASTNode` abstract base class and implement the visitor pattern via `accept(visitor)` method.

#### Node Categories

**Program Structure:**
- `Program` - Root node
- `MethodDeclaration` - Function/method
- `Block` - Block of statements

**Statements:**
- `VariableDeclaration`
- `IfStatement`
- `WhileStatement`, `DoWhileStatement`, `ForStatement`
- `ReturnStatement`, `BreakStatement`, `ContinueStatement`
- `ExpressionStatement`

**Expressions:**
- `BinaryExpression` - Binary operations (a + b)
- `UnaryExpression` - Unary operations (!a, ++b)
- `Assignment` - Assignments
- `MethodCall` - Function calls
- `FieldAccess` - Object.field
- `ArrayAccess` - Array[index]
- `ConditionalExpression` - Ternary (? :)
- `CastExpression` - Type casts

**Literals:**
- `IntegerLiteral`, `FloatLiteral`
- `StringLiteral`, `CharacterLiteral`
- `BooleanLiteral`, `NullLiteral`
- `Identifier`, `ArrayInitializer`

### 4. Parser

**File:** `src/parser.py`

#### Algorithm
Recursive Descent Parser - implements grammar rules as recursive methods.

#### Grammar Hierarchy (simplified)
```
Program          → Statement*
Statement        → MethodDecl | VarDecl | IfStmt | WhileStmt | ForStmt | ...
Expression       → TernaryExpr
TernaryExpr      → LogicalOr (? Expression : Expression)?
LogicalOr        → LogicalAnd (|| LogicalAnd)*
LogicalAnd       → BitwiseOr (&& BitwiseOr)*
BitwiseOr        → BitwiseXor (| BitwiseXor)*
BitwiseXor       → BitwiseAnd (^ BitwiseAnd)*
BitwiseAnd       → Equality (& Equality)*
Equality         → Relational ((== | !=) Relational)*
Relational       → Shift ((< | > | <= | >=) Shift)*
Shift            → Additive ((>> | << | >>>) Additive)*
Additive         → Multiplicative ((+ | -) Multiplicative)*
Multiplicative   → Unary ((* | / | %) Unary)*
Unary            → (++ | -- | ! | ~ | + | -)? Postfix
Postfix          → Primary (++ | -- | . | [ | ()*
Primary          → Literal | Identifier | ( Expression ) | new | ...
```

#### Key Methods
- `parse()` - Main entry point
- `parse_statement()` - Dispatch to specific statement parsers
- `parse_expression()` - Parse expressions with precedence
- `parse_type()` - Parse Java types

#### Error Recovery
- Provides detailed error messages with line/column info
- Distinguishes between lexer, parser, semantic errors

### 5. Semantic Analyzer

**File:** `src/semantic_analyzer.py`

#### Purpose
Validate semantic correctness without runtime execution.

#### Analysis Performed
✅ Variable declaration tracking  
✅ Scope management (method and block scopes)  
✅ Undefined variable detection  
✅ Parameter binding in method calls  
✅ Type compatibility (basic)  

#### Symbol Table
Stack-based symbol table:
```
Stack of Scopes:
[
  GlobalScope: { method1, method2, ... },
  MethodScope: { param1, param2, localVar1, ... },
  BlockScope: { localVar2, localVar3, ... }
]
```

#### Complexity
- Time: O(n) where n = AST nodes
- Space: O(s) where s = number of scopes × symbols per scope

### 6. Code Generator

**File:** `src/code_generator.py`

#### Design Pattern
Visitor pattern - Each AST node type has a corresponding `visit_*` method.

#### Code Generation Process

1. **Tree Traversal** - DFS traversal of AST
2. **Code Emission** - Generate Python code with proper indentation
3. **Import Management** - Track and emit required imports
4. **Operator Mapping** - Map Java operators to Python equivalents

#### Key Features
- Proper indentation handling
- Operator precedence preservation
- Type conversion handling
- Special case handling (System.out.println → print)

#### Complexity
- Time: O(n) where n = AST nodes
- Space: O(m) where m = output lines

## Data Flow Example

### Input Java Code
```java
public class Test {
    public static void main(String[] args) {
        int x = 5;
        System.out.println(x);
    }
}
```

### After Lexical Analysis
```
Token: public (PUBLIC)
Token: class (CLASS)
Token: Test (IDENTIFIER)
Token: { (LBRACE)
Token: public (PUBLIC)
...
```

### After Parsing (AST Structure)
```
Program
├── MethodDeclaration (main)
│   ├── Return Type: void
│   ├── Parameters: [String[] args]
│   └── Body: Block
│       ├── VariableDeclaration
│       │   ├── Type: int
│       │   ├── Name: x
│       │   └── Initializer: IntegerLiteral(5)
│       └── MethodCall
│           ├── Receiver: FieldAccess(System.out)
│           ├── Method: println
│           └── Arguments: [Identifier(x)]
```

### After Semantic Analysis
```
Symbols:
- main (method)
  - args (parameter)
  - x (variable, type: int)
Validation: ✓ All symbols valid, no duplicates
```

### After Code Generation
```python
def main(args):
    x = 5
    print(x)
```

## Error Handling Strategy

### Exception Hierarchy
```
Java2PythonException (base)
├── LexerException
├── ParserException  
├── SemanticException
└── CodeGenerationException
```

### Error Information
Each exception includes:
- Error message
- Source location (line:column)
- Context information

### Error Reporting Example
```
Lexer Error at 5:12 - Unterminated string literal
                     ^
                     Line 5, Column 12
```

## Performance Characteristics

### Time Complexity
| Phase | Complexity | Notes |
|-------|-----------|-------|
| Lexing | O(n) | Linear scan of input |
| Parsing | O(n) | Tree construction |
| Semantic | O(n) | Tree traversal |
| Codegen | O(n) | Tree traversal |
| **Total** | **O(n)** | Linear overall |

### Space Complexity
| Component | Complexity | Notes |
|-----------|-----------|-------|
| Token stream | O(m) | m = number of tokens |
| AST | O(n) | n = number of statements |
| Symbol table | O(s) | s = number of symbols |
| Output | O(o) | o = output length |
| **Total** | **O(n)** | Dominated by AST |

## Extension Points

### Adding a New Language Construct

1. **Define Token Type** (if needed)
   ```python
   # In src/token.py
   NEW_KEYWORD = auto()
   ```

2. **Add Grammar Rule**
   ```python
   # In src/parser.py
   def parse_new_construct(self):
       # Parser code
   ```

3. **Create AST Node**
   ```python
   # In src/ast_nodes.py
   class NewConstructNode(ASTNode):
       def accept(self, visitor):
           return visitor.visit_new_construct(self)
   ```

4. **Add Code Generator**
   ```python
   # In src/code_generator.py
   def visit_new_construct(self, node: NewConstructNode):
       # Generate Python code
   ```

5. **Add Tests**
   ```python
   # In tests/
   def test_new_construct():
       # Test code
   ```

## Design Patterns Used

1. **Visitor Pattern** - For AST traversal and code generation
2. **Recursive Descent** - For parsing
3. **Strategy Pattern** - For different error handling strategies
4. **Stack-Based Scoping** - For symbol table management

## Future Improvements

- [ ] Optimization passes (dead code elimination, constant folding)
- [ ] Better error recovery in parser
- [ ] Support for more Java features
- [ ] Performance profiling and optimization
- [ ] Intermediate representation (IR) phase
- [ ] Multiple code generator targets
- [ ] IDE integration

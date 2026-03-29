# Design Document

## Design Goals

1. **Correctness** - Accurately translate Java semantics to Python
2. **Maintainability** - Clean, readable code following best practices
3. **Extensibility** - Easy to add support for more Java features
4. **Error Handling** - Clear, helpful error messages
5. **Performance** - Efficient translation even for large files

## Design Decisions

### 1. Recursive Descent Parser

**Choice:** Recursive descent parser instead of parser generator  

**Rationale:**
- ✅ Easier to understand and debug
- ✅ Better error recovery
- ✅ More readable code
- ✅ Better for educational purposes
- ❌ More code to write (mitigated by templates)

**Alternative Considered:**
- ANTLR: Would reduce code, but adds external dependency and steeper learning curve

### 2. Visitor Pattern for Code Generation

**Choice:** Visitor pattern for AST traversal  

**Rationale:**
- ✅ Clean separation of concerns
- ✅ Easy to add new visitors (e.g., optimizers, type checkers)
- ✅ Single responsibility principle
- ✅ Standard OOP pattern

**Alternative Considered:**
- Direct methods on AST nodes: More tightly coupled, harder to extend

### 3. Stack-Based Symbol Table

**Choice:** Stack of scopes for symbol management  

**Rationale:**
- ✅ Handles nested scopes naturally
- ✅ Push on scope entry, pop on exit
- ✅ Easy to implement
- ✅ Good for most cases

**Limitation:** Doesn't handle complex cases like closures (acceptable for MVP)

### 4. AST-Based Code Generation

**Choice:** Generate Python code from complete AST  

**Rationale:**
- ✅ Allows multiple passes on AST
- ✅ Enables optimization before code gen
- ✅ Separates concerns clearly
- ✅ Easier debugging

**Alternative Considered:**
- Direct translation during parsing: Faster but less flexible

### 5. Type System Simplification

**Choice:** Basic type tracking without full type inference  

**Rationale:**
- ✅ Sufficient for MVP
- ✅ Reduces complexity significantly
- ✅ Matches Python's dynamicism
- ❌ Doesn't catch all type errors

**Future Enhancement:**
- Add full type inference and checking

### 6. Java-to-Python Type Mapping

**Mapping Strategy:**

```
int/byte/short/long  →  Python int
float/double         →  Python float
boolean              →  Python bool
String               →  Python str
char                 →  Python str
null                 →  Python None
ArrayList            →  Python list
HashMap              →  Python dict
```

**Rationale:**
- Python's dynamic typing absorbs most Java types
- Special cases (ArrayList, HashMap) mapped to Python equivalents
- No explicit cast generation (implicit in Python)

### 7. Module Structure

**Directory Layout:**

```
src/                           # Core translator
├── token.py                   # Token definitions
├── lexer.py                   # Tokenization
├── ast_nodes.py               # AST definitions
├── parser.py                  # Parsing
├── semantic_analyzer.py       # Semantic analysis
├── code_generator.py          # Python code generation
└── exceptions.py              # Custom exceptions

tests/                          # Test suites
├── test_lexer.py
├── test_parser.py
├── test_generator.py
└── sample_programs/

examples/                       # Sample Java files
├── input/                     # Java programs
└── output/                    # Generated Python

docs/                          # Documentation
├── README.md
├── ARCHITECTURE.md
└── DESIGN.md

main.py                        # CLI entry point
requirements.txt               # Dependencies
.gitignore                     # Git ignore rules
```

**Rationale:**
- Separation of concerns
- Clear package structure
- Easy to locate components
- Professional project layout

### 8. Error Handling Strategy

**Exception Hierarchy:**

```
Java2PythonException
├── LexerException           (tokenization errors)
├── ParserException          (syntax errors)
├── SemanticException        (semantic errors)
└── CodeGenerationException  (codegen errors)
```

**Rationale:**
- Allows fine-grained error catching
- Different error messages per phase
- Line/column information for debugging

### 9. Statement/Expression Classification

**Statements:**
- Variable declarations
- If/while/for/do-while loops
- Return/break/continue
- Blocks
- Expression statements

**Expressions:**
- Binary/unary operations
- Method calls
- Array access
- Literals
- Identifiers
- Assignments

**Rationale:**
- Follows grammar definition
- Clear distinction improves readability

### 10. Special Case Handling

**System.out.println → print()**

```python
# Java
System.out.println("hello");

# Python
print("hello")
```

**Rationale:**
- Most common Java I/O pattern
- Direct Python equivalent exists
- Makes generated code more idiomatic

## Code Quality Standards

### Style Guide
- PEP 8 for Python code
- Type hints in function signatures
- Docstrings for all public methods
- Clear variable naming

### Testing Strategy
- Unit tests for each component
- Integration tests for full pipeline
- Edge case coverage
- Error condition testing

### Documentation
- README with usage examples
- Architecture document
- Detailed design decisions
- Code comments for complex logic

## Performance Considerations

### Time Complexity
- Lexing: O(n) - single pass
- Parsing: O(n) - tree construction
- Semantic analysis: O(n) - tree traversal
- Code generation: O(n) - tree traversal
- **Overall: O(n)**

### Space Complexity
- Token stream: O(m) - proportional to code length
- AST: O(n) - proportional to statement count
- **Overall: O(n)**

### Optimization Opportunities (Future)
- [ ] Lazy AST construction
- [ ] Streaming code generation
- [ ] Symbol table optimization
- [ ] Intermediate representation optimization

## Extensibility Points

### Adding New Java Features

1. **New Type Support**
   - Add to Java type list
   - Implement type mapping to Python
   - Update code generator

2. **New Statement Type**
   - Create AST node
   - Add parsing rule
   - Implement visitor method
   - Add test cases

3. **New Expression Type**
   - Create AST node
   - Add parsing rule
   - Implement visitor method
   - Handle operator precedence if applicable

### Adding New Output Language

1. Implement new visitor class inheriting from base generator
2. Override visit methods with language-specific code gen
3. Register in CLI options

## Known Limitations

### Java Feature Gaps
- No class/interface support
- No generics
- No lambda expressions
- No stream API
- No exception handling
- Limited array support

### Python Generation Gaps
- No type hints in output (could be added)
- No docstring generation (could be added)
- Simplified do-while conversion
- Limited Standard Library support

## Future Enhancements

### Phase 2 (Medium complexity)
- [ ] Class declarations and inheritance
- [ ] Interface support
- [ ] Better array handling
- [ ] Generics support
- [ ] Exception handling translation

### Phase 3 (Advanced)
- [ ] Lambda expressions
- [ ] Stream API to list comprehensions
- [ ] Java to other languages (Go, Rust, C#)
- [ ] IDE plugins
- [ ] Web-based translator UI

## Security Considerations

- ✅ No arbitrary code execution
- ✅ No file system modification (only output)
- ✅ Input validation in lexer
- ✅ Safe error reporting
- ✅ No external dependencies that execute code

## Testing Philosophy

### Test Categories
1. **Unit Tests** - Individual components
2. **Integration Tests** - Component interactions
3. **E2E Tests** - Full pipeline
4. **Regression Tests** - Known issues

### Test Coverage Goals
- Minimum 80% code coverage
- 100% coverage for critical paths
- Edge case handling
- Error condition coverage

## Maintenance Plan

### Code Review Checklist
- [ ] Follows PEP 8
- [ ] Has docstrings
- [ ] Includes tests
- [ ] No breaking changes
- [ ] Performance acceptable
- [ ] Error handling complete

### Documentation Updates
- [ ] README updated if behavior changed
- [ ] Architecture doc reflects changes
- [ ] Inline comments added for complex code
- [ ] Examples updated as needed

## Backward Compatibility

Current versioning: 1.0.0

Any breaking changes to the command-line interface or generated Python syntax will bump the minor version. Feature additions within the same minor version will maintain backward compatibility.

---

**Document Version:** 1.0  
**Last Updated:** March 2026  
**Status:** Complete

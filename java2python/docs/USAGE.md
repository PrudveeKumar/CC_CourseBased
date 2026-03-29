# Usage Guide

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Basic Setup

```bash
# Navigate to project directory
cd java2python

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Translator

### Web Interface (New)

Run the translator with a sleek browser UI (two editors: Java input and Python output):

```bash
python web_app.py
```

Then open:

```text
http://127.0.0.1:5000
```

Features:
- Side-by-side Java and Python editors
- One-click translation (or Ctrl/Cmd + Enter)
- Copy-to-clipboard button
- Built-in sample loader
- Smooth animated UI feedback

### Command-Line Usage

#### Basic Translation
```bash
python main.py program.java
```
Output file: `program.py`

#### Specify Output File
```bash
python main.py program.java output.py
```
Output file: `output.py`

#### Verbose Mode
```bash
python main.py program.java -v
python main.py program.java output.py --verbose
```

Shows translation progress and debug information.

#### Get Help
```bash
python main.py -h
python main.py --help
```

### Programmatic Usage

```python
from main import Translator

# Create translator instance
translator = Translator(verbose=True)

# Translate code string
java_code = """
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
"""

python_code = translator.translate(java_code)
print(python_code)

# Or translate file
output_file = translator.translate_file("input.java", "output.py")
print(f"Translated to: {output_file}")
```

## Sample Programs

Several example programs are provided in `examples/input/`:

### 1. Simple Arithmetic (simple_arithmetic.java)
- Basic variable declarations
- Arithmetic operations
- System.out.println

```bash
python main.py examples/input/simple_arithmetic.java
```

### 2. Functions (functions.java)
- Method declarations
- Parameters and return values
- Method calls

```bash
python main.py examples/input/functions.java
```

### 3. Control Flow (control_flow.java)
- If-else statements
- While loops
- For loops

```bash
python main.py examples/input/control_flow.java
```

### 4. Fibonacci (fibonacci.java)
- Recursive functions
- Complex control flow
- Ternary operators

```bash
python main.py examples/input/fibonacci.java
```

## Understanding the Output

### Variable Declarations

**Java:**
```java
int x = 5;
String name = "Alice";
double pi = 3.14;
```

**Python Output:**
```python
x = 5
name = "Alice"
pi = 3.14
```

### Functions/Methods

**Java:**
```java
public static int add(int a, int b) {
    return a + b;
}
```

**Python Output:**
```python
def add(a, b):
    return (a + b)
```

### Control Structures

**Java:**
```java
if (x > 5) {
    System.out.println("large");
} else {
    System.out.println("small");
}
```

**Python Output:**
```python
if (x > 5):
    print("large")
else:
    print("small")
```

### Loops

**For Loops:**
```java
// Java
for (int i = 0; i < 10; i = i + 1) {
    System.out.println(i);
}

// Python (converted to while loop)
i = 0
while (i < 10):
    print(i)
    i = (i + 1)
```

**While Loops:**
```java
// Java
while (x > 0) {
    System.out.println(x);
    x = x - 1;
}

// Python
while (x > 0):
    print(x)
    x = (x - 1)
```

## Operator Translation

### Arithmetic
- `+`, `-`, `*`, `/` mostly map directly
- Java `/` (integer division) → Python `//`
- All others: `+`, `-`, `*`, `%` map directly

### Logical
- `&&` → `and`
- `||` → `or`
- `!` → `not`

### Comparison
- `==`, `!=`, `<`, `>`, `<=`, `>=` map directly

### Bitwise
- `&`, `|`, `^`, `~` map directly
- `<<`, `>>` map directly
- `>>>` → `>>` (simplified)

## Error Messages and Debugging

### Lexical Error Example
```
Lexer Error at 5:12 - Unterminated string literal
```
- Line 5, Column 12
- Check for missing closing quote

### Parser Error Example
```
Parser Error at 10:8 - Expected ';' after variable declaration
```
- Line 10, Column 8
- Check for missing semicolon

### Semantic Error Example
```
Semantic Error at 15 - Undefined variable: unknownVar
```
- Variable used without declaration
- Check variable name spelling

### Resolution Tips
1. Check the line number in original Java file
2. Look at the context described in error message
3. Use `-v` flag for more detailed output
4. Common causes:
   - Missing semicolons
   - Closed braces/parentheses
   - Undefined variables
   - Type mismatches

## Working with Generated Code

### Running Generated Python

```bash
# Translate Java to Python
python main.py input.java output.py

# Run the Python code
python output.py
```

### Common Issues

#### Missing Standard Library
**Problem:** Generated code references undefined functions

**Solution:** Add imports or define helper functions

```python
# Add to top of generated file
def println(x):
    print(x)
```

#### Type-Related Issues
**Problem:** Python doesn't enforce types like Java

**Solution:** Generated code is dynamically typed, so add type hints if needed:

```python
# Add type hints manually if desired
def add(a: int, b: int) -> int:
    return a + b
```

#### Array/List Issues
**Problem:** Java arrays translated to Python lists

**Solution:** Use Python list methods:

```python
# Instead of arr.length, use len(arr)
# Instead of arr[i], use arr[i] (same syntax)
```

## Advanced Features

### Handling System.out.println

This is automatically translated:
```java
System.out.println(x);           // → print(x)
System.out.println(x + " " + y); // → print((x + " ") + y)
```

### Type Casts

Type casts are converted to Python type functions:
```java
int x = (int) 3.14;              // → x = int(3.14)
String s = (String) obj;         // → s = str(obj)
```

### Ternary Operator

Ternary expressions use Python's conditional expression:
```java
int max = a > b ? a : b;         // → max = (a if (a > b) else b)
```

### Arrays

Basic array support:
```java
int[] arr = {1, 2, 3};           // → arr = [1, 2, 3]
int x = arr[0];                  // → x = arr[0]
```

## Performance Tips

### File Size Limits
- Small files (< 10KB): Translates instantly
- Medium files (10KB - 100KB): < 1 second
- Large files (> 100KB): May take a few seconds

### Optimization
For large projects:
1. Translate files one at a time
2. Use separate modules in Python
3. Implement Python-specific optimizations after translation

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"
**Solution:** Run from the java2python directory:
```bash
cd java2python
python main.py input.java
```

### "Unable to find input file"
**Solution:** Check file path and extension:
```bash
python main.py /path/to/file.java
```

### "Unterminated string literal" error
**Solution:** Check for unescaped quotes in strings:
```java
String s = "He said \"Hello\"";  // Escape quotes properly
```

### Generated code has syntax errors
**Solution:** 
1. Check error line number
2. Try simpler code first
3. Review supported features
4. Check for unsupported Java constructs

## Best Practices

### Input Organization
```
src/
├── constants.java
├── utils.java
├── main.java
└── ...
```

### Translate Files in Order
- Translate dependencies first
- Combine translated files if needed

### Post-Processing
After translation, consider:
- Adding Python package structure
- Adding type hints for clarity
- Refactoring for Python idioms
- Adding docstrings

### Example Post-Processing Script
```python
# convert_to_python.py
#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

java_dir = Path("src")
py_dir = Path("output")

py_dir.mkdir(exist_ok=True)

for java_file in java_dir.glob("*.java"):
    py_file = py_dir / f"{java_file.stem}.py"
    print(f"Converting {java_file} → {py_file}")
    subprocess.run([sys.executable, "main.py", str(java_file), str(py_file)])

print("Conversion complete!")
```

## FAQ

### Q: Does it handle classes?
**A:** No, class definitions are not currently supported. Only methods and functions.

### Q: Can it translate exception handling?
**A:** No, try-catch blocks are not supported. This is noted for future versions.

### Q: What about imports?
**A:** Java imports are skipped during parsing. Add Python imports manually if needed.

### Q: Can I translate to other languages?
**A:** Currently only Python. The architecture allows for future language targets.

### Q: Is the generated code optimized?
**A:** No, it's a direct translation. Optimize manually if needed.

### Q: Can I handle custom classes?
**A:** For now, use 'object' or Python classes as placeholders and adapt manually.

### Q: What about annotations?
**A:** Annotations are not supported. They're skipped in parsing.

### Q: How do I handle dependencies?
**A:** Translate each Java file separately, then manage dependencies in the Python module structure.

## Getting Help

1. Check this documentation
2. Review example programs
3. Read error messages carefully (they're detailed)
4. Look at test files for how to use the translator
5. Examine generated output to understand translation rules

## Reporting Issues

When reporting issues:
1. Provide the Java code that causes the problem
2. Include the error message
3. Note the Python version used
4. Include output of `python main.py -v input.java`

---

**Version:** 1.0.0  
**Last Updated:** March 2026

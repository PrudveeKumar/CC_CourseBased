#!/usr/bin/env python3
"""
Java to Python Translator
Main entry point for the translator.
"""

import sys
import os
from pathlib import Path

from src.lexer import Lexer
from src.parser import Parser
from src.semantic_analyzer import SemanticAnalyzer
from src.code_generator import PythonCodeGenerator
from src.exceptions import Java2PythonException


class Translator:
    """Main translator class."""
    
    def __init__(self, verbose: bool = False):
        """Initialize the translator."""
        self.verbose = verbose
    
    def translate(self, java_code: str) -> str:
        """
        Translate Java code to Python.
        
        Args:
            java_code: The Java source code to translate
            
        Returns:
            The generated Python code
            
        Raises:
            Java2PythonException: If translation fails
        """
        try:
            # Step 1: Lexical Analysis
            if self.verbose:
                print("[*] Performing lexical analysis...")
            
            lexer = Lexer(java_code)
            tokens = lexer.tokenize()
            
            if self.verbose:
                print(f"[+] Generated {len(tokens)} tokens")
            
            # Step 2: Parsing
            if self.verbose:
                print("[*] Parsing...")
            
            parser = Parser(tokens)
            ast = parser.parse()
            
            if self.verbose:
                print(f"[+] Generated AST with {len(ast.statements)} statements")
            
            # Step 3: Semantic Analysis
            if self.verbose:
                print("[*] Performing semantic analysis...")
            
            semantic_analyzer = SemanticAnalyzer()
            is_valid = semantic_analyzer.analyze(ast)
            
            if not is_valid:
                errors = semantic_analyzer.get_errors()
                if self.verbose:
                    print(f"[!] Found {len(errors)} semantic errors:")
                    for error in errors:
                        print(f"    - {error}")
            
            if self.verbose:
                print("[+] Semantic analysis complete")
            
            # Step 4: Code Generation
            if self.verbose:
                print("[*] Generating Python code...")

            generator = PythonCodeGenerator()
            python_code = generator.generate(ast)

            if self.verbose:
                print("[+] Code generation complete")

            return python_code

        except Java2PythonException as e:
            raise e
        except Exception as e:
            raise Java2PythonException(f"Unexpected error: {str(e)}")

    def translate_with_stats(self, java_code: str) -> dict:
        """
        Translate Java code to Python and return code + translation stats.

        Returns a dict with keys: python_code, stats (token_count, input_lines,
        output_lines, ast_statements, semantic_warnings).
        """
        try:
            lexer = Lexer(java_code)
            tokens = lexer.tokenize()

            parser = Parser(tokens)
            ast = parser.parse()

            semantic_analyzer = SemanticAnalyzer()
            semantic_analyzer.analyze(ast)
            warnings = semantic_analyzer.get_errors()

            generator = PythonCodeGenerator()
            python_code = generator.generate(ast)

            return {
                "python_code": python_code,
                "stats": {
                    "token_count": len(tokens),
                    "input_lines": java_code.count("\n") + 1,
                    "output_lines": python_code.count("\n") + 1,
                    "ast_statements": len(ast.statements),
                    "semantic_warnings": warnings,
                },
            }

        except Java2PythonException as e:
            raise e
        except Exception as e:
            raise Java2PythonException(f"Unexpected error: {str(e)}")
        
        except Java2PythonException as e:
            raise e
        except Exception as e:
            raise Java2PythonException(f"Unexpected error: {str(e)}")
    
    def translate_file(self, input_file: str, output_file: str = None):
        """
        Translate a Java file to Python.
        
        Args:
            input_file: Path to the Java source file
            output_file: Path to write the Python output (optional)
        """
        try:
            # Read input file
            with open(input_file, 'r', encoding='utf-8') as f:
                java_code = f.read()
            
            if self.verbose:
                print(f"[*] Read {len(java_code)} characters from {input_file}")
            
            # Translate
            python_code = self.translate(java_code)
            
            # Write output
            if output_file is None:
                # Generate output filename
                input_path = Path(input_file)
                output_file = input_path.stem + '.py'
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(python_code)
            
            if self.verbose:
                print(f"[+] Wrote output to {output_file}")
            
            return output_file
        
        except FileNotFoundError:
            raise Java2PythonException(f"Input file not found: {input_file}")
        except IOError as e:
            raise Java2PythonException(f"IO error: {str(e)}")


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("Java to Python Translator")
        print("Usage: python main.py <input.java> [output.py] [-v|--verbose]")
        print()
        print("Examples:")
        print("  python main.py program.java              # Output to program.py")
        print("  python main.py program.java output.py    # Specify output file")
        print("  python main.py program.java -v           # Verbose output")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = None
    verbose = False
    
    # Parse additional arguments
    for arg in sys.argv[2:]:
        if arg in ['-v', '--verbose']:
            verbose = True
        elif not arg.startswith('-'):
            output_file = arg
    
    try:
        translator = Translator(verbose=verbose)
        result_file = translator.translate_file(input_file, output_file)
        print(f"Translation successful! Output: {result_file}")
    except Java2PythonException as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

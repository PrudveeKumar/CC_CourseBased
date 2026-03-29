"""Flask web interface for Java to Python translator."""

import os

from flask import Flask, jsonify, render_template, request

from main import Translator
from src.exceptions import (
    Java2PythonException,
    LexerException,
    ParserException,
    SemanticException,
    CodeGenerationException,
)


app = Flask(__name__)
translator = Translator(verbose=False)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/translate", methods=["POST"])
def translate_code():
    try:
        payload = request.get_json(silent=True) or {}
        java_code = payload.get("java_code", "")

        if not java_code.strip():
            return jsonify({"error": {"type": "empty", "message": "Please enter Java code to translate.", "phase": "input"}}), 400

        result = translator.translate_with_stats(java_code)
        return jsonify({
            "python_code": result["python_code"],
            "stats": result["stats"],
        })

    except LexerException as exc:
        return jsonify({"error": {
            "type": "LexerError",
            "phase": "lexer",
            "message": exc.message,
            "line": exc.line,
            "column": exc.column,
            "display": str(exc),
        }}), 400

    except ParserException as exc:
        return jsonify({"error": {
            "type": "ParserError",
            "phase": "parser",
            "message": exc.message,
            "line": exc.line,
            "column": exc.column,
            "display": str(exc),
        }}), 400

    except SemanticException as exc:
        return jsonify({"error": {
            "type": "SemanticError",
            "phase": "semantic",
            "message": exc.message,
            "line": exc.line,
            "column": None,
            "display": str(exc),
        }}), 400

    except CodeGenerationException as exc:
        return jsonify({"error": {
            "type": "CodeGenError",
            "phase": "codegen",
            "message": str(exc),
            "line": None,
            "column": None,
            "display": str(exc),
        }}), 400

    except Java2PythonException as exc:
        return jsonify({"error": {
            "type": "TranslationError",
            "phase": "unknown",
            "message": str(exc),
            "line": None,
            "column": None,
            "display": str(exc),
        }}), 400

    except Exception as exc:
        return jsonify({"error": {
            "type": "InternalError",
            "phase": "internal",
            "message": f"Unexpected error: {exc}",
            "line": None,
            "column": None,
            "display": f"Internal Error: {exc}",
        }}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5050"))
    app.run(host="0.0.0.0", port=port, debug=True)

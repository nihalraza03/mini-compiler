# Name: Syed Muhammad Nihal
# SID: 66044

from flask import Flask, render_template, request

from compiler_core import tokenize, build_symbol_table, check_syntax

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    code = ""
    tokens = []
    symbols = {}
    lex_error = None
    verdict = None

    if request.method == "POST":
        code = request.form.get("code", "")
        tokens, lex_error = tokenize(code)

        if not lex_error and not tokens:
            lex_error = "Nothing to compile. Please type a declaration."

        # Phases 2 and 3 run only if Phase 1 passed
        if not lex_error:
            symbols = build_symbol_table(tokens)
            verdict = check_syntax(tokens)

    return render_template("index.html", code=code, tokens=tokens,
                           symbols=symbols, lex_error=lex_error,
                           verdict=verdict)


if __name__ == "__main__":
    app.run()

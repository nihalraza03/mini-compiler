# Name: Syed Muhammad Nihal
# SID: 66044

from flask import Flask, render_template, request

from compiler_core import (tokenize, build_symbol_table, check_syntax,
                           first_follow, ll1_table, ll1_trace,
                           shift_reduce_trace, generate_tac, optimize_tac,
                           generate_target)

app = Flask(__name__)

MAX_LENGTH = 500


@app.route("/", methods=["GET", "POST"])
def index():
    data = {"code": "", "optimize": False, "tokens": [], "lex_error": None}

    if request.method == "POST":
        code = request.form.get("code", "")
        data["code"] = code
        data["optimize"] = "optimize" in request.form

        if len(code) > MAX_LENGTH:
            tokens, lex_error = [], f"Input is too long (limit {MAX_LENGTH} characters)."
        else:
            tokens, lex_error = tokenize(code)

        if not lex_error and not tokens:
            lex_error = "Nothing to compile. Please type a declaration."

        data["tokens"] = tokens
        data["lex_error"] = lex_error

        # Phases 2 onwards run only if Phase 1 passed
        if not lex_error:
            data["symbols"] = build_symbol_table(tokens)
            data["verdict"] = check_syntax(tokens)
            data["sets"] = first_follow()
            data["columns"], data["table"] = ll1_table()

            # traces and code generation need a successful parse
            if data["verdict"][0]:
                data["ll1_rows"] = ll1_trace(tokens)
                data["sr_rows"] = shift_reduce_trace(tokens)
                tac = generate_tac(tokens)
                data["tac"] = tac

                if data["optimize"]:
                    names = {value for kind, value in tokens if kind == "IDENTIFIER"}
                    data["optimized"] = optimize_tac(tac, names)
                    tac = data["optimized"]

                data["target"] = generate_target(tac)

    return render_template("index.html", **data)


if __name__ == "__main__":
    app.run()

# Name: Syed Muhammad Nihal
# SID: 66044
# Mini Compiler - Phases 1 to 3 (from Lab 3, Lab 4 and Lab 5)

import re

# ---------- Phase 1: Lexical Analysis (Lab 3) ----------

TOKEN_SPECIFICATION = [
    ("COMMENT", r"//[^\n]*|/\*[\s\S]*?\*/"),
    ("STRING", r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')"""),
    ("FLOAT", r"\d+\.\d+"),
    ("INTEGER", r"\d+"),
    ("KEYWORD", r"\b(?:int|float|if|else|while|for|return)\b"),
    ("IDENTIFIER", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("REL_OP", r"==|!=|<=|>=|<|>"),
    ("LOGICAL_OP", r"&&|\|\||!"),
    ("ARITH_OP", r"[+\-*/%]"),
    ("ASSIGN", r"="),
    ("SEPARATOR", r"[;,(){}]"),
    ("SKIP", r"\s+"),
    ("MISMATCH", r"."),
]

master_pattern = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPECIFICATION)
)


def tokenize(code):
    """Returns (tokens, error). error is None if there is no lexical error."""
    tokens = []

    for match in master_pattern.finditer(code):
        kind = match.lastgroup
        value = match.group()

        if kind == "SKIP" or kind == "COMMENT":
            continue

        if kind == "MISMATCH":
            position = match.start() + 1
            return [], f"Unexpected character '{value}' at position {position}"

        tokens.append((kind, value))

    return tokens, None


# ---------- Phase 2: Symbol Table (Lab 4) ----------

class SymbolTable_Nihal:
    def __init__(self):
        self.table = {}

    def insert(self, name, data_type):
        if name in self.table:          # already declared, do not add again
            return False
        self.table[name] = {"id": len(self.table) + 1, "type": data_type}
        return True


def build_symbol_table(tokens):
    st = SymbolTable_Nihal()

    # a declaration is: int/float followed by an identifier
    for i in range(len(tokens) - 1):
        kind, value = tokens[i]
        next_kind, next_value = tokens[i + 1]

        if value in ("int", "float") and next_kind == "IDENTIFIER":
            st.insert(next_value, value)

    return st.table


# ---------- Phase 3: Recursive-Descent Parser (Lab 5) ----------
# S  -> D D*
# D  -> (int | float) id [ = B ] ;
# B  -> E [ relop E ]
# E  -> T ((+ | -) T)*
# T  -> F ((* | / | %) F)*
# F  -> - F | ( B ) | id | number

class Nihal_Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.error = None

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return ("END", "end of input")

    def match(self, expected):
        # expected can be a token value like ";" or a token type like "IDENTIFIER"
        kind, value = self.current()
        if value == expected or kind == expected:
            self.pos += 1
            return True
        return False

    def fail(self, expected):
        if self.error is None:
            found = self.current()[1]
            self.error = (f"Syntax error at token {self.pos + 1}: "
                          f"expected {expected}, but found '{found}'")
        return False

    # one declaration
    def D(self):
        if not (self.match("int") or self.match("float")):
            return self.fail("'int' or 'float'")

        if not self.match("IDENTIFIER"):
            return self.fail("an identifier")

        if self.match("="):
            if not self.B():
                return False
            if not self.match(";"):
                return self.fail("an operator or ';'")
        elif not self.match(";"):
            return self.fail("'=' or ';'")

        return True

    # arithmetic expression with an optional comparison
    def B(self):
        if not self.E():
            return False
        if self.match("REL_OP"):
            return self.E()
        return True

    # addition and subtraction
    def E(self):
        if not self.T():
            return False
        while self.match("+") or self.match("-"):
            if not self.T():
                return False
        return True

    # multiplication and division
    def T(self):
        if not self.F():
            return False
        while self.match("*") or self.match("/") or self.match("%"):
            if not self.F():
                return False
        return True

    # unary minus, parentheses, identifier or number
    def F(self):
        if self.match("-"):
            return self.F()

        if self.match("IDENTIFIER") or self.match("INTEGER") or self.match("FLOAT"):
            return True

        if self.match("("):
            if not self.B():
                return False
            if not self.match(")"):
                return self.fail("')'")
            return True

        return self.fail("an identifier, number or '('")

    def parse(self):
        if not self.D():
            return False
        while self.pos < len(self.tokens):
            if not self.D():
                return False
        return True


def check_syntax(tokens):
    """Returns (success, message)."""
    parser = Nihal_Parser(tokens)
    try:
        if parser.parse():
            return True, "Syntax is correct. The declaration was accepted."
        return False, parser.error
    except RecursionError:
        return False, "Syntax error: expression is nested too deeply"

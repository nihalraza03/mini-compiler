# Name: Syed Muhammad Nihal
# SID: 66044
# Mini Compiler - Phases 1 to 8 (from Labs 3, 4, 5, 6, 7, 8, 10 and 12)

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


# ---------- Grammar used by Phases 3 to 8 ----------
#   decl -> type id = expr ;
#   expr -> term rest
#   rest -> op term rest | e
#   term -> id | int-lit | float-lit
# Shift-Reduce uses the same expression written as:  E -> E op T | T

OPERATORS = ["+", "-", "*", "/", "%"]
END = "$"


def _terminal(token):
    """Changes a token into the grammar symbol it stands for."""
    kind, value = token
    if value in ("int", "float"):
        return "type"
    if kind == "IDENTIFIER":
        return "id"
    if kind == "INTEGER":
        return "int-lit"
    if kind == "FLOAT":
        return "float-lit"
    if value in OPERATORS:
        return "op"
    return value


def split_declarations(tokens):
    """Cuts the token list after every ';' so each declaration is parsed alone."""
    declarations = []
    current = []
    for token in tokens:
        current.append(token)
        if token[1] == ";":
            declarations.append(current)
            current = []
    if current:
        declarations.append(current)
    return declarations


# ---------- Phase 3: Recursive-Descent Parser (Lab 5) ----------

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
        if self.pos < len(self.tokens):
            if _terminal(self.tokens[self.pos]) == expected:
                self.pos += 1
                return True
        return False

    def fail(self, expected):
        found = self.current()[1]
        self.error = (f"Syntax error at token {self.pos + 1}: "
                      f"expected {expected}, but found '{found}'")
        return False

    def decl(self):
        if not self.match("type"):
            return self.fail("'int' or 'float'")
        if not self.match("id"):
            return self.fail("an identifier")
        if not self.match("="):
            return self.fail("'='")
        if not self.expr():
            return False
        if not self.match(";"):
            return self.fail("an operator or ';'")
        return True

    # expr -> term rest   (the while loop does the work of 'rest')
    def expr(self):
        if not self.term():
            return False
        while self.match("op"):
            if not self.term():
                return False
        return True

    def term(self):
        if self.match("id") or self.match("int-lit") or self.match("float-lit"):
            return True
        return self.fail("an identifier or a number")

    def parse(self):
        if not self.decl():
            return False
        while self.pos < len(self.tokens):
            if not self.decl():
                return False
        return True


def check_syntax(tokens):
    """Returns (success, message)."""
    parser = Nihal_Parser(tokens)
    if parser.parse():
        return True, "Syntax is correct. The declaration was accepted."
    return False, parser.error


# ---------- Phase 4: FIRST and FOLLOW (Lab 6, computed by hand) ----------

def first_follow():
    # (non-terminal, FIRST, FOLLOW)
    return [
        ("decl", "int, float", "$"),
        ("expr", "id, int-lit, float-lit", ";"),
        ("rest", "+, -, *, /, %, ε", ";"),
        ("term", "id, int-lit, float-lit", "+, -, *, /, %, ;"),
    ]


# ---------- Phase 5: LL(1) Predictive Parsing (Lab 7) ----------

# hand-built parsing table: (non-terminal, lookahead) -> right hand side
TABLE = {
    ("decl", "type"): ["type", "id", "=", "expr", ";"],
    ("expr", "id"): ["term", "rest"],
    ("expr", "int-lit"): ["term", "rest"],
    ("expr", "float-lit"): ["term", "rest"],
    ("rest", "op"): ["op", "term", "rest"],
    ("rest", ";"): [],
    ("term", "id"): ["id"],
    ("term", "int-lit"): ["int-lit"],
    ("term", "float-lit"): ["float-lit"],
}
NONTERMINALS = ["decl", "expr", "rest", "term"]
COLUMNS = ["type", "id", "int-lit", "float-lit", "op", ";"]


def ll1_table():
    """Returns the table as a grid: (column names, rows)."""
    rows = []
    for nt in NONTERMINALS:
        cells = []
        for column in COLUMNS:
            production = TABLE.get((nt, column))
            if production is None:
                cells.append("-")
            else:
                cells.append(f"{nt} → {' '.join(production) or 'ε'}")
        rows.append((nt, cells))
    return COLUMNS, rows


def ll1_trace(tokens):
    """Rows of (step, stack, remaining input, action). Stack top is on the left."""
    rows = []

    for declaration in split_declarations(tokens):
        stack = ["decl", END]
        i = 0

        while True:
            values = [value for kind, value in declaration[i:]] + [END]
            current = _terminal(declaration[i]) if i < len(declaration) else END
            top = stack[0]
            row = [len(rows) + 1, " ".join(stack), " ".join(values)]

            if top == END and current == END:
                rows.append(row + ["ACCEPT"])
                break
            elif top == current:                      # match terminal
                rows.append(row + [f"match '{values[0]}'"])
                stack.pop(0)
                i += 1
            elif (top, current) in TABLE:             # expand non-terminal
                production = TABLE[(top, current)]
                rows.append(row + [f"{top} → {' '.join(production) or 'ε'}"])
                stack = production + stack[1:]
            else:
                rows.append(row + ["ERROR"])
                return rows

    return rows


# ---------- Phase 6: Shift-Reduce Parsing (Lab 8) ----------

def get_expression(declaration):
    """The tokens between '=' and ';'."""
    return declaration[3:-1]


def reduce_once(stack):
    """Applies one grammar rule to the top of the stack, if any rule fits."""
    symbols = [symbol for symbol, text in stack]

    if symbols and symbols[-1] in ("id", "int-lit", "float-lit"):
        rule = f"reduce T → {symbols[-1]}"
        stack[-1] = ("T", "T")
        return rule

    if symbols[-3:] == ["E", "op", "T"]:
        del stack[-3:]
        stack.append(("E", "E"))
        return "reduce E → E op T"

    if symbols == ["T"]:
        stack[-1] = ("E", "E")
        return "reduce E → T"

    return None


def shift_reduce_trace(tokens):
    rows = []

    for declaration in split_declarations(tokens):
        remaining = get_expression(declaration)
        stack = []

        while True:
            stack_text = " ".join([END] + [text for symbol, text in stack])
            input_text = " ".join([value for kind, value in remaining] + [END])
            row = [len(rows) + 1, stack_text, input_text]

            action = reduce_once(stack)
            if action:
                rows.append(row + [action])
            elif remaining:
                token = remaining.pop(0)
                stack.append((_terminal(token), token[1]))
                rows.append(row + [f"shift {token[1]}"])
            elif [symbol for symbol, text in stack] == ["E"]:
                rows.append(row + ["ACCEPT"])
                break
            else:
                rows.append(row + ["ERROR"])
                return rows

    return rows


# ---------- Phase 7: Three-Address Code (Lab 10) ----------

def generate_tac(tokens):
    tac = []
    temp = 1
    used = {value for kind, value in tokens if kind == "IDENTIFIER"}

    for declaration in split_declarations(tokens):
        name = declaration[1][1]
        values = [value for kind, value in get_expression(declaration)]
        left = values[0]

        # take one operator and one operand at a time, left to right
        for i in range(1, len(values), 2):
            while f"t{temp}" in used:        # do not clash with a user variable
                temp += 1
            tac.append(f"t{temp} = {left} {values[i]} {values[i + 1]}")
            left = f"t{temp}"
            temp += 1

        tac.append(f"{name} = {left}")

    return tac


# ---------- Bonus: Constant Folding ----------

def _number(text):
    return float(text) if "." in text or "e" in text else int(text)


def _calculate(a, op, b):
    """Returns the answer as text, or None if it should not be folded."""
    try:
        x, y = _number(a), _number(b)
        both_int = isinstance(x, int) and isinstance(y, int)
        if op == "+":
            result = x + y
        elif op == "-":
            result = x - y
        elif op == "*":
            result = x * y
        elif both_int:
            quotient = abs(x) // abs(y)          # integer division like C
            if (x < 0) != (y < 0):
                quotient = -quotient
            result = quotient if op == "/" else x - y * quotient
        elif op == "/":
            result = x / y
        else:
            return None                          # % is only for integers
        if str(result) in ("inf", "-inf", "nan"):
            return None
        return str(result)
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def optimize_tac(tac, user_names):
    constants = {}          # temporaries whose value is already known
    optimized = []

    for line in tac:
        target, right = line.split(" = ")
        parts = right.split()
        for i in (0, 2):
            if i < len(parts):
                parts[i] = constants.get(parts[i], parts[i])

        if len(parts) == 3:
            answer = _calculate(parts[0], parts[1], parts[2])
            if answer is not None:
                parts = [answer]

        # remember only temporaries (user variables can be declared again)
        is_temp = target not in user_names and len(parts) == 1
        if is_temp and (parts[0][0].isdigit() or parts[0][0] == "-"):
            constants[target] = parts[0]

        optimized.append(f"{target} = {' '.join(parts)}")

    return optimized


# ---------- Phase 8: Target Code (Lab 12) ----------

OPCODES = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD"}


def generate_target(tac):
    code = []

    for line in tac:
        target, right = line.split(" = ")
        parts = right.split()

        code.append(f"LOAD  {parts[0]}")
        if len(parts) == 3:
            code.append(f"{OPCODES[parts[1]]:<6}{parts[2]}")
        code.append(f"STORE {target}")

    return code

"""calcengine: the calculator's brain, no GTK. Typing rules (what a key press does to the
expression) and an exact decimal evaluator."""
import re
from decimal import Decimal, DivisionByZero, InvalidOperation, getcontext, localcontext

getcontext().prec = 28
PI = Decimal("3.14159265358979323846264338")
E = Decimal("2.71828182845904523536028747")
NUMBER = re.compile(r"\d+(?:\.\d*)?|\.\d+")
OPS = "+−×÷^"


class CalcError(Exception):
    pass


# ---- evaluating ----------------------------------------------------------------------
def tokenize(text):
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        m = NUMBER.match(text, i)
        if m:
            out.append(("num", Decimal(m.group().rstrip(".") or "0") if m.group() != "." else Decimal(0)))
            i = m.end()
        elif ch in "+−×÷^()%²√πe":
            out.append((ch, None))
            i += 1
        else:
            raise CalcError("bad input")
    return out


class Parser:
    """expr := term (('+'|'−') term)*      term := factor (('×'|'÷')? factor)*
    factor := '−' factor | power           power := post ('^' factor)?
    post := primary ('%' | '²')*           primary := number | const | '(' expr ')' | '√' primary
    Two things next to each other multiply: 2π, 3(4+1), 2√9."""

    def __init__(self, tokens):
        self.t = tokens
        self.i = 0

    def peek(self):
        return self.t[self.i][0] if self.i < len(self.t) else None

    def take(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def parse(self):
        value = self.expr()
        if self.i != len(self.t):
            raise CalcError("bad input")
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "−"):
            op = self.take()[0]
            rhs = self.term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def starts_primary(self):
        return self.peek() in ("num", "(", "√", "π", "e")

    def term(self):
        value = self.factor()
        while True:
            if self.peek() in ("×", "÷"):
                op = self.take()[0]
                rhs = self.factor()
                if op == "×":
                    value = value * rhs
                else:
                    if rhs == 0:
                        raise CalcError("Can't divide by 0")
                    value = value / rhs
            elif self.starts_primary():
                value = value * self.factor()
            else:
                return value

    def factor(self):
        if self.peek() == "−":
            self.take()
            return -self.factor()
        return self.power()

    def power(self):
        base = self.post()
        if self.peek() == "^":
            self.take()
            exp = self.factor()
            try:
                if base == 0 and exp < 0:
                    raise CalcError("Can't divide by 0")
                if exp == exp.to_integral_value() and abs(exp) < 10000:
                    return base ** int(exp)
                if base < 0:
                    raise CalcError("Invalid input")
                return base ** exp
            except (InvalidOperation, OverflowError):
                raise CalcError("Invalid input")
        return base

    def post(self):
        value = self.primary()
        while self.peek() in ("%", "²"):
            value = value / 100 if self.take()[0] == "%" else value * value
        return value

    def primary(self):
        kind = self.peek()
        if kind == "num":
            return self.take()[1]
        if kind == "π":
            self.take()
            return PI
        if kind == "e":
            self.take()
            return E
        if kind == "(":
            self.take()
            value = self.expr()
            if self.peek() == ")":
                self.take()
            return value
        if kind == "√":
            self.take()
            value = self.post_or_primary()
            if value < 0:
                raise CalcError("Invalid input")
            return value.sqrt()
        raise CalcError("bad input")

    def post_or_primary(self):
        return self.primary()


def balance(text):
    """Close any parentheses left open, and drop a dangling operator, so a live preview works."""
    text = text.rstrip(OPS)
    while text.endswith("(") or text.endswith("√"):
        text = text[:-1].rstrip(OPS)
    return text + ")" * (text.count("(") - text.count(")"))


def evaluate(text):
    text = balance(text)
    if not text:
        raise CalcError("empty")
    with localcontext() as ctx:
        ctx.prec = 28
        try:
            return Parser(tokenize(text)).parse()
        except (InvalidOperation, DivisionByZero):
            raise CalcError("Invalid input")
        except (IndexError, OverflowError):
            raise CalcError("bad input")


def plain(value):
    """A result as the plain text that goes back into the expression."""
    with localcontext() as ctx:
        ctx.prec = 15
        value = +value
    if value == value.to_integral_value() and abs(value) < Decimal("1e15"):
        return str(int(value)).replace("-", "−")
    mag = abs(value)
    if mag >= Decimal("1e15") or mag < Decimal("1e-9"):
        text = format(value, ".10E")
        mant, exp = text.split("E")
        mant = mant.rstrip("0").rstrip(".")
        return f"{mant}E{int(exp)}".replace("-", "−")
    return format(value.normalize(), "f").replace("-", "−")


def pretty(text):
    """Thousands separators in the numbers of an expression, for showing."""
    def group(m):
        whole, dot, frac = m.group().partition(".")
        return f"{int(whole or 0):,}" + dot + frac if whole else m.group()
    return re.sub(r"\d+(?:\.\d*)?", group, text)


# ---- typing ---------------------------------------------------------------------------
class Calc:
    """What the keys do. `expr` is the text being typed; after '=' it holds the result and
    `fresh` is set, so a digit starts over and an operator carries on."""

    def __init__(self):
        self.clear()

    def clear(self):
        self.expr = ""
        self.fresh = False
        self.note = ""          # the finished expression shown small after '='
        self.error = ""

    def key(self, k):
        self.error = ""
        if k == "C":
            return self.clear()
        if k == "⌫":
            self.expr = "" if self.fresh else self.expr[:-1]
            self.note = "" if self.fresh else self.note
            self.fresh = False
            return
        if k == "=":
            return self.equals()
        if k in "0123456789":
            return self.digit(k)
        if k == ".":
            return self.dot()
        if k in OPS:
            return self.operator(k)
        if k == "±":
            return self.negate()
        if k == "1/x":
            return self.reciprocal()
        if k in "()":
            return self.paren(k)
        if k in ("%", "²"):
            return self.postfix(k)
        if k in ("√", "π", "e"):
            return self.prefix(k)

    def start_over_if_fresh(self):
        if self.fresh:
            self.expr, self.fresh, self.note = "", False, ""

    def last(self):
        return self.expr[-1:] 

    def digit(self, d):
        self.start_over_if_fresh()
        m = re.search(r"\d+(?:\.\d*)?$", self.expr)
        if m and m.group() == "0":
            self.expr = self.expr[:m.start()]
        elif self.last() in ("π", "e", ")", "%", "²"):
            self.expr += "×"
        self.expr += d

    def dot(self):
        self.start_over_if_fresh()
        m = re.search(r"\d*\.?\d*$", self.expr)
        if "." in m.group():
            return
        if not m.group():
            self.expr += "0"
        self.expr += "."

    def operator(self, op):
        self.fresh, self.note = False, self.note if not self.fresh else ""
        if not self.expr:
            if op == "−":
                self.expr = "−"
            return
        if self.expr == "−" or self.last() == "(" and op != "−":
            return
        if self.last() in OPS:
            if op == "−" and self.last() in "×÷^":     # 5×−3
                self.expr += op
                return
            self.expr = self.expr[:-1] + op
            if len(self.expr) >= 2 and self.expr[-2] in OPS:   # 5×−3 then +: drop both
                self.expr = self.expr[:-2] + op
            return
        if self.last() == "√":
            return
        self.expr += op

    def paren(self, p):
        self.start_over_if_fresh()
        if p == "(":
            self.expr += "("
            return
        opens, closes = self.expr.count("("), self.expr.count(")")
        if opens > closes and self.last() and self.last() not in OPS + "(√":
            self.expr += ")"

    def postfix(self, k):
        self.fresh, self.note = False, ""
        if self.last() and (self.last().isdigit() or self.last() in ")%²πe."):
            self.expr += k

    def prefix(self, k):
        m = re.search(r"\d+(?:\.\d*)?$", self.expr)
        if k == "√" and m:                  # 9 then √ takes the root of the 9
            self.fresh = False
            self.expr = self.expr[:m.start()] + "√" + m.group()
            return
        self.start_over_if_fresh()
        self.expr += k

    def negate(self):
        self.fresh = False
        m = re.fullmatch(r"−(\d+(?:\.\d*)?(?:E[+−]?\d+)?)", self.expr)    # a negative result
        if m:
            self.expr = m.group(1)
            return
        m = re.search(r"\(−(\d+(?:\.\d*)?)\)$", self.expr)
        if m:
            self.expr = self.expr[:m.start()] + m.group(1)
            return
        m = re.search(r"\d+(?:\.\d*)?$", self.expr)
        if m:
            self.expr = self.expr[:m.start()] + "(−" + m.group() + ")"
        elif not self.expr:
            self.expr = "−"

    def reciprocal(self):
        if not self.expr:
            return
        self.fresh, self.note = False, ""
        self.expr = "1÷(" + self.expr + ")"

    def equals(self):
        if not self.expr:
            return
        try:
            value = evaluate(self.expr)
        except CalcError as err:
            self.error = str(err) if str(err) not in ("empty", "bad input") else "Invalid input"
            return
        self.note = pretty(balance(self.expr)) + " ="
        self.expr = plain(value)
        self.fresh = True

    # ---- what to show ---------------------------------------------------------------
    def big(self):
        return pretty(self.expr) if self.expr else "0"

    def small(self):
        """Under the big line: the finished expression, or a live preview of the answer."""
        if self.error:
            return self.error
        if self.fresh:
            return self.note
        if not re.search(r"[+−×÷^%²√()πe]", self.expr[1:] if self.expr[:1] == "−" else self.expr):
            return ""
        try:
            return "= " + pretty(plain(evaluate(self.expr)))
        except CalcError:
            return ""

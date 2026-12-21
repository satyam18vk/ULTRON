"""Restricted arithmetic parser; never evaluates Python source."""
import ast, operator, math
_BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow}
_UN={ast.UAdd:operator.pos,ast.USub:operator.neg}
def calculate(expression):
    if not isinstance(expression,str) or len(expression)>200: raise ValueError("expression must be at most 200 characters")
    try: node=ast.parse(expression,mode="eval").body
    except SyntaxError as e: raise ValueError("invalid expression") from e
    def run(n):
        if isinstance(n,ast.Constant) and type(n.value) in (int,float): value=n.value
        elif isinstance(n,ast.UnaryOp) and type(n.op) in _UN: value=_UN[type(n.op)](run(n.operand))
        elif isinstance(n,ast.BinOp) and type(n.op) in _BIN:
            a,b=run(n.left),run(n.right)
            if isinstance(n.op,ast.Pow) and (abs(b)>100 or abs(a)>1e100): raise ValueError("exponent too large")
            value=_BIN[type(n.op)](a,b)
        else: raise ValueError("unsupported expression")
        if not math.isfinite(float(value)) or abs(value)>1e100: raise ValueError("result out of range")
        return value
    try: return run(node)
    except ZeroDivisionError as e: raise ValueError("division by zero") from e
def calculator(expression): return calculate(expression)

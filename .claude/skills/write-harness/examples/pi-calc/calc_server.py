"""An MCP server with one tool, calc: an arithmetic expression evaluated exactly. Standard library only.

MCP over stdio is JSON-RPC 2.0, one message per line: the harness starts this program and writes requests to its
stdin, and it answers each on stdout. It answers initialize, tools/list, tools/call and ping, and ignores
notifications (messages with no id).
"""

import ast
import json
import operator
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction

TOOL = {
    "name": "calc",
    "description": (
        "Evaluate an arithmetic expression exactly, with no floating-point error: numbers, + - * / ** %, parentheses, "
        "and round(x, n) (halves round up). Answers the exact value as a decimal (to 12 places if it does not end). "
        "Example: round(18 * 1.08875 / 2, 2)"
    ),
    "inputSchema": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]},
}
OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}


def evaluate(node: ast.AST) -> Fraction:
    if isinstance(node, ast.Expression):
        return evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return Fraction(str(node.value))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = evaluate(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left, right = evaluate(node.left), evaluate(node.right)
        if isinstance(node.op, ast.Pow) and right.denominator != 1:
            raise ValueError("only whole powers are exact")
        return OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "round" and len(node.args) in (1, 2) and not node.keywords:
        places = int(evaluate(node.args[1])) if len(node.args) == 2 else 0
        value = Decimal(evaluate(node.args[0]).numerator) / Decimal(evaluate(node.args[0]).denominator)
        return Fraction(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))
    raise ValueError(f"not arithmetic: {ast.unparse(node)}")


def shown(value: Fraction) -> str:
    exact = Decimal(value.numerator) / Decimal(value.denominator)
    text = format(exact.quantize(Decimal("1e-12")) if exact.as_tuple().exponent < -12 else exact, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "calc", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call" and params.get("name") == "calc":
        try:
            text, failed = shown(evaluate(ast.parse(str(params.get("arguments", {}).get("expression", "")), mode="eval"))), False
        except (SyntaxError, ValueError, ZeroDivisionError) as error:
            text, failed = f"error: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
    except LookupError as error:
        reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
    print(json.dumps(reply), flush=True)

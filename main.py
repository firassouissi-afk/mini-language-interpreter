"""Interpret a small, restricted Python-like language."""

from __future__ import annotations

import argparse
import ast
from pathlib import Path
from typing import Any

BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.FloorDiv: lambda a, b: a // b,
    ast.Mod: lambda a, b: a % b,
}
COMPARES = {
    ast.Eq: lambda a, b: a == b,
    ast.NotEq: lambda a, b: a != b,
    ast.Lt: lambda a, b: a < b,
    ast.LtE: lambda a, b: a <= b,
    ast.Gt: lambda a, b: a > b,
    ast.GtE: lambda a, b: a >= b,
}


class MiniInterpreter:
    """Execute assignments, print calls, branches, and bounded loops."""

    def __init__(self, step_limit: int = 10000) -> None:
        self.variables: dict[str, Any] = {}
        self.step_limit = step_limit
        self.steps = 0
        self.output: list[str] = []

    def evaluate(self, node: ast.AST) -> Any:
        """Evaluate supported expressions without executing Python code."""
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, bool)):
            return node.value
        if isinstance(node, ast.Name):
            if node.id not in self.variables:
                raise ValueError(f"Unknown variable: {node.id}")
            return self.variables[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BINOPS:
            return BINOPS[type(node.op)](self.evaluate(node.left), self.evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = self.evaluate(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in COMPARES:
            left, right = self.evaluate(node.left), self.evaluate(node.comparators[0])
            return COMPARES[type(node.ops[0])](left, right)
        raise ValueError(f"Unsupported expression: {type(node).__name__}")

    def execute_block(self, statements: list[ast.stmt]) -> None:
        """Execute a block and enforce the global statement limit."""
        for statement in statements:
            self.steps += 1
            if self.steps > self.step_limit:
                raise ValueError("Execution step limit exceeded.")
            if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
                target = statement.targets[0]
                if not isinstance(target, ast.Name):
                    raise ValueError("Only simple variable assignments are supported.")
                self.variables[target.id] = self.evaluate(statement.value)
            elif isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call):
                call = statement.value
                if not isinstance(call.func, ast.Name) or call.func.id != "print" or len(call.args) != 1:
                    raise ValueError("Only print(expression) calls are supported.")
                self.output.append(str(self.evaluate(call.args[0])))
            elif isinstance(statement, ast.If):
                block = statement.body if self.evaluate(statement.test) else statement.orelse
                self.execute_block(block)
            elif isinstance(statement, ast.While):
                while self.evaluate(statement.test):
                    self.execute_block(statement.body)
            else:
                raise ValueError(f"Unsupported statement: {type(statement).__name__}")

    def run(self, source: str) -> list[str]:
        """Execute source and return printed values."""
        tree = ast.parse(source, mode="exec")
        self.execute_block(tree.body)
        return self.output


def main() -> None:
    """Run a file or a simple line-by-line REPL."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    interpreter = MiniInterpreter()
    try:
        if args.file:
            lines = interpreter.run(args.file.read_text(encoding="utf-8"))
            print("\n".join(lines))
        else:
            while True:
                try:
                    line = input("mini> ")
                except EOFError:
                    break
                if line.strip() in {"quit", "exit"}:
                    break
                try:
                    print("\n".join(interpreter.run(line)))
                except (SyntaxError, ValueError, ZeroDivisionError) as error:
                    print(f"Error: {error}")
    except (OSError, SyntaxError, ValueError, ZeroDivisionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

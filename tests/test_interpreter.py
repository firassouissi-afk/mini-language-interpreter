"""Tests for expression evaluation, control flow, and loop limits."""

import pytest

from main import MiniInterpreter


def test_variables_arithmetic_and_loop():
    """Variables and a bounded while loop produce expected output."""
    program = "x = 2\nwhile x < 5:\n    x = x + 1\nprint(x)"
    assert MiniInterpreter().run(program) == ["5"]


def test_if_else_and_unsafe_statements_are_rejected():
    """Branches work and unsupported call execution is denied."""
    assert MiniInterpreter().run("x = 1\nif x == 1:\n    print(7)\nelse:\n    print(0)") == ["7"]
    with pytest.raises(ValueError, match="Unsupported"):
        MiniInterpreter().run("import os")


def test_infinite_loop_hits_step_limit():
    """The loop cannot execute beyond the configured budget."""
    with pytest.raises(ValueError, match="step limit"):
        MiniInterpreter(step_limit=5).run("x = 1\nwhile x > 0:\n    x = x + 1")

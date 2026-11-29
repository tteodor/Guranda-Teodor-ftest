import pytest
import libcst as cst

from ftest.config import MutationConfig
from ftest.registry import TestRegistry
from ftest.mutation.transformer import ArithmeticMutation, CompareMutation
from ftest.mutation.decorator import ftest_mutation, RemoveDecorator, CreateMutant, run_mutation_task
TestRegistry.__test__ = False

def test_arithmetic_mutation():
    tree = cst.parse_module("def sum(a, b): return a + b")
    mutant = tree.visit(ArithmeticMutation())
    assert "a - b" in mutant.code
    tree = cst.parse_module("def diff(a, b): return a - b")
    mutant = tree.visit(ArithmeticMutation())
    assert "a + b" in mutant.code

def test_compare_mutation():
    tree = cst.parse_module("def eq(a, b): return a == b")
    mutant = tree.visit(CompareMutation())
    assert "a != b" in mutant.code
    tree = cst.parse_module("def gt(a, b): return a > b")
    mutant = tree.visit(CompareMutation())
    assert "a < b" in mutant.code

def test_run_mutation():
    tests=[{"a": 1, "b": 1}, {"a": 0, "b": 0}]
    expected = [2, 0]
    @ftest_mutation(tests=tests, expected_results=expected)
    def add(a: int, b: int):
        return a + b

    run_mutation_task(add, tests, expected, MutationConfig(arithmetic=True))


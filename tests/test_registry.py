import pytest
import libcst as cst

from ftest.config import FuzzingConfig, MutationConfig
from ftest.fuzzing.generator import BoundDataGenerator
from ftest.fuzzing.decorator import ftest_fuzzing
from ftest.registry import TestRegistry
from ftest.mutation.transformer import ArithmeticMutation, CompareMutation
from ftest.mutation.decorator import ftest_mutation
TestRegistry.__test__ = False

def test_registry_singleton():
    registry1 = TestRegistry()
    registry2 = TestRegistry()
    assert registry1 is registry2

def test_regisrty_registration():
    registry = TestRegistry()
    @ftest_fuzzing()
    def foo():
        pass

    @ftest_mutation(
        tests=[{"a": 1}],
        expected_results=[1]
    )
    def boo():
        pass

    assert registry.fuzzing_targets[-1]['func'].__name__ == "foo"
    assert registry.mutation_targets[-1]['func'].__name__ == "boo"
    assert registry.mutation_targets[-1]['tests'] == [{"a": 1}]
    registry.run_all()


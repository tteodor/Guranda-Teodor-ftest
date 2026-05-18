import pytest
import libcst as cst

from ftest.config import FuzzingConfig
from ftest.fuzzing.generator import BoundDataGenerator
from ftest.fuzzing.decorator import ftest_fuzzing, run_fuzzing_task
from ftest.registry import TestRegistry
TestRegistry.__test__ = False

def test_int_generation():
    config = FuzzingConfig(min_int=-1000000, max_int=1000, use_random=True)
    data = BoundDataGenerator.get_bound(int, config)

    assert -1000000 in data
    assert 1000 in data
    assert 0 in data
    for i in data:
        assert -1000000 <= i <= 1000

def test_string_generation():
    config = FuzzingConfig(str_max_len=10, use_random=True)
    data = BoundDataGenerator.get_bound(str, config)

    assert "" in data
    assert "a" * 10 in data
    assert "Кириллица" in data
    for i in data:
        assert len(i) <= 10

def test_list_generation():
    config = FuzzingConfig(list_max_len=20, use_random=True)
    data = BoundDataGenerator.get_bound(list, config)

    assert [] in data
    for i in data:
        assert len(i) <= 20

def test_dict_generation():
    config = FuzzingConfig(use_random=False)
    data = BoundDataGenerator.get_bound(dict, config)

    assert {} in data

def test_run_fuzzing():
    def foo(a: int, b: str, c: list, d: dict):
        if a == 0:
            raise ValueError
        return 0

    def check_func(input: int, res: int):
        return res is True
    
    run_fuzzing_task(foo, FuzzingConfig(use_random=True, min_int=-10, max_int=10, max_runs=100), check_func)
    run_fuzzing_task(foo, FuzzingConfig(use_random=False, min_int=-10, max_int=10, max_runs=100), check_func)


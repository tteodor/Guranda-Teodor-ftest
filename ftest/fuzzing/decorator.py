import inspect
import itertools
from functools import wraps
from typing import Callable, Any, Dict

from ftest.registry import TestRegistry, logger
from ftest.config import FuzzingConfig
from ftest.exceptions import SignatureParsingError, FuzzingGenerationError
from ftest.reports import ConsoleReport, TestSuiteLog, FuzzingTestResult
from ftest.fuzzing.generator import BoundDataGenerator

class FuzzingSignatureParsing:
    @staticmethod
    def extract_type_hints(func: Callable) -> Dict[str, Any]:
        try:
            sig = inspect.signature(func)
        except ValueError as e:
            raise SignatureParsingError
        
        return {
            name: param.annotation if param.annotation is not inspect.Parameter.empty else Any
            for name, param in sig.parameters.items()
        }

def ftest_fuzzing(config: FuzzingConfig = FuzzingConfig(), check_func: Callable = None) -> Callable:
    """Декоратор регистрирует функцию для фаззинга"""
    def decorator(func: Callable) -> Callable:
        TestRegistry().register_fuzzing(func, config, check_func)
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator

def run_fuzzing_task(func: Callable, config: FuzzingConfig, check_func: Callable = None):
    """Функция для запуска фаззинга"""
    hints = FuzzingSignatureParsing.extract_type_hints(func)
    bound_data = []

    for param in hints.keys():
        bound_data.append(BoundDataGenerator.get_bound(hints[param], config))
    
    test_matrix = list(itertools.product(*bound_data))
    log = TestSuiteLog(target_func_name=func.__name__)

    if config.use_random:
        for idx in range(config.max_runs):
            test_kwargs = {
                name: BoundDataGenerator.get_random_value(hint, config)
                for name, hint in hints.items()
            }
            try:
                result = func(**test_kwargs)
                if check_func is not None and not check_func(test_kwargs, result):
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Failed',
                                   tuple(test_kwargs.values()), "failed on check_func"))
                else:
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Passed',
                                   tuple(test_kwargs.values()), "failed on check_func"))
            except Exception as e:
                log.add_result(FuzzingTestResult(f'test_{idx}', 'Failed',
                               tuple(test_kwargs.values()), type(e).__name__ + ': ' + str(e)))
    else:
        for idx, combo in enumerate(test_matrix):
            test_kwargs = dict(zip(hints.keys(), combo))
            try:
                result = func(**test_kwargs)
                if check_func is not None and not check_func(test_kwargs, result):
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Failed on check_func', combo))
                else:
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Passed', combo))
            except Exception as e:
                log.add_result(FuzzingTestResult(f'test_{idx}', 'Failed', combo, type(e).__name__ + ': ' + str(e)))
    
    ConsoleReport.summary_report(log.target, log.passed_tests, log.total_tests, log._results)


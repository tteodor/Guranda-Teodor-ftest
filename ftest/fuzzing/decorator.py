import inspect
import itertools
from functools import wraps
from typing import Callable, Any, Dict

from ftest.exceptions import SignatureParsingError, FuzzingGenerationError
from ftest.reports import ReportProtocol, ConsoleReport, TestSuiteLog, FuzzingTestResult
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

def fuzzing(report: ReportProtocol = ConsoleReport()) -> Callable:
    """Декоратор для фаззинг тестирования"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            hints = FuzzingSignatureParsing.extract_type_hints(func)
            bound_data = []
            
            for param in hints.keys():
                bound_data.append(BoundDataGenerator.get_bound(hints[param]))
            
            test_matrix = list(itertools.product(*bound_data))
            log = TestSuiteLog(target_func_name=func.__name__)

            for idx, combo in enumerate(test_matrix):
                test_kwargs = dict(zip(hints.keys(), combo))
                try:
                    func(**test_kwargs)
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Passed', combo))
                except Exception as e:
                    log.add_result(FuzzingTestResult(f'test_{idx}', 'Failed', combo, type(e).__name__ + ': ' + str(e)))
            
            report.summary_report(log.target, log.passed_tests, log.total_tests, log._results)
            return func(*args, **kwargs)
        return wrapper
    return decorator


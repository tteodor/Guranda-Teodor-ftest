import inspect
import libcst as cst
import textwrap

from functools import wraps
from typing import Callable, List, Any, Dict

from ftest.registry import TestRegistry, logger
from ftest.config import MutationConfig
from ftest.exceptions import FtestBaseError, MutationError
from ftest.mutation.transformer import ArithmeticMutation, CompareMutation

class RemoveDecorator(cst.CSTTransformer):
    """Убираем декоратор mutation чтобы избежать рекурсии"""
    def __init__(self, target_decorator: str):
        self.target = target_decorator
    
    def leave_FunctionDef(self, original_node: cst.FunctionDef, updated_node: cst.FunctionDef) -> cst.FunctionDef:
        filtered_decs = []
        for dec in updated_node.decorators:
            dec_name = ""
            if isinstance(dec.decorator, cst.Name):
                dec_name = dec.decorator.value
            elif isinstance(dec.decorator, cst.Call) and isinstance(dec.decorator.func, cst.Name):
                dec_name = dec.decorator.func.value
            
            if dec_name != self.target:
                filtered_decs.append(dec)
        
        return updated_node.with_changes(decorators=tuple(filtered_decs))

class CreateMutant:
    """Класс создающий мутанта"""
    @staticmethod
    def create_mutant(source_code: str, original_func: Callable) -> Callable:
        globals_env = original_func.__globals__.copy()
        locals_env = {}

        try:
            exec(source_code, globals_env, locals_env)
        except Exception as e:
            raise MutationError(f'Ошибка создания мутанта: {e}')
        
        mutant_func = locals_env.get(original_func.__name__)
        return mutant_func

def ftest_mutation(tests: List[Dict[str, Any]], expected_results: List[Any],
                   config: MutationConfig = MutationConfig()) -> Callable:
    """Декоратор регистрирует функцию для мутационного тестирования"""
    def decorator(func: Callable) -> Callable:
        TestRegistry().register_mutation(func, tests, expected_results, config)
        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator

def run_mutation_task(func: Callable, tests: List[Dict[str, Any]], expected_results: List[Any],
                   config: MutationConfig):
    try:
        source_code = inspect.getsource(func)
    except Exception as e:
        raise FtestBaseError(f'Не удалось извлечь исходный код: {e}')
    
    tree = cst.parse_module(textwrap.dedent(source_code))
    tree_mutated = tree.visit(RemoveDecorator(target_decorator = "ftest_mutation"))
    if config.arithmetic:
        tree_mutated = tree_mutated.visit(ArithmeticMutation())
    if config.comparisons:
        tree_mutated = tree_mutated.visit(CompareMutation())
    mutant_func = CreateMutant.create_mutant(tree_mutated.code, func)

    killed = 0
    total = 0
    logger.info(f"\n[MUTATION] запуск для {func.__name__}")
    for test, expected in zip(tests, expected_results):
        flag_killed = False
        total += 1
        try:
            if mutant_func(**test) != expected:
                killed += 1
                flag_killed = True
        except Exception:
            killed += 1
            flag_killed = True

        status = ""
        if flag_killed:
            status = f'[Passed] {total}'
        else:
            status = f'[Failed] {total}\nВходные данные: {test}'
        logger.info(status)
    
    logger.info(f'[{func.__name__}] Мутационное тестирование завершено. Убито мутантов: {killed}/{len(tests)}')


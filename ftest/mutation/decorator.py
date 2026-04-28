import inspect
import libcst as cst

from functools import wraps
from typing import Callable, List, Any, Dict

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

def mutation(tests: List[Dict[str, Any]], expected_results: List[Any]) -> Callable:
    """Декоратор для мутационного тестирования"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                source_code = inspect.getsource(func)
            except Exception as e:
                raise FtestBaseError(f'Не удалось извлечь исходный код: {e}')
            
            tree = cst.parse_module(source_code)
            tree_mutated = tree.visit(RemoveDecorator(target_decorator = "mutation"))
            tree_mutated = tree_mutated.visit(ArithmeticMutation())
            tree_mutated = tree_mutated.visit(CompareMutation())
            mutant_func = CreateMutant.create_mutant(tree_mutated.code, func)

            killed = 0
            total = 0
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

                if flag_killed:
                    print(f'[Passed] {total}')
                else:
                    print(f'[Failed] {total}')
                    print(f'Входные данные: {test}')
            
            print(f'[{func.__name__}] Мутационное тестирование завершено. Убито мутантов: {killed}/{len(tests)}')

            return func(*args, **kwargs)
        return wrapper
    return decorator


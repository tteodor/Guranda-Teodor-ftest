from typing import Callable, Any, Dict, List
import logging
from ftest.config import FuzzingConfig, MutationConfig

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger('ftest')

class TestRegistry:
    """Синглтон для хранения и запуска тестов"""
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(TestRegistry, cls).__new__(cls)
            cls._instance.fuzzing_targets = []
            cls._instance.mutation_targets = []
        return cls._instance
    
    def register_fuzzing(self, func: Callable, config: FuzzingConfig, check_func: Callable = None):
        self.fuzzing_targets.append({'func': func, 'config': config, 'check_func': check_func})
        logger.debug(f'Зарегистрированна функция для фаззинга: {func.__name__}')
    
    def register_mutation(self, func: Callable, tests: List[Dict[str, Any]],
                          expected: List[Any], config: MutationConfig):
        self.mutation_targets.append({
            'func': func,
            'tests': tests,
            'expected': expected,
            'config': config
        })
        logger.debug(f'Зарегистрированна функция для мутационного тестирования: {func.__name__}')
    
    def run_all(self):
        """Единая команда для запуска всех тестов"""
        logger.info("\n====== запуск ftest ======\n")
        
        from ftest.fuzzing.decorator import run_fuzzing_task
        for target in self.fuzzing_targets:
            run_fuzzing_task(target['func'], target['config'], target['check_func'])
        
        from ftest.mutation.decorator import run_mutation_task
        for target in self.mutation_targets:
            run_mutation_task(target['func'], target['tests'], target['expected'], target['config'])
        logger.info("\n====== тестирование ftest завершено ======\n")


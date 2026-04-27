from typing import Protocol, List, Any, runtime_checkable
from dataclasses import dataclass

@dataclass(frozen=True)
class FuzzingTestResult:
    """Структура для логов фаззинга"""
    test_id: str
    status: str
    input_data: tuple
    error_message: str = ""

@runtime_checkable
class ReportProtocol(Protocol):
    """Протокол  для генерации результатов"""
    def summary_report(self, target: str, passed: int, total: int, details: List[FuzzingTestResult]) -> None:
        pass

class ConsoleReport:
    """Вывод результатов в стандартный поток вывода"""
    def summary_report(self, target: str, passed: int, total: int, details: List[FuzzingTestResult]) -> None:
        print(f'\n[{target}] Фаззинг завершен. Пройдено: {passed}/{total}')
        for res in details:
            print(f'[{res.status}] {res.test_id}')
            if res.status == 'Failed':
                print(f'Входные данные: {res.input_data}\nОшибка: {res.error_message}')

class TestSuiteLog:
    """Хранилище результатов тестов"""
    def __init__(self, target_func_name: str):
        self.target = target_func_name
        self._results: List[FuzzingTestResult] = []
    
    def add_result(self, result: FuzzingTestResult):
        self._results.append(result)
    
    @property
    def passed_tests(self) -> int:
        return sum(1 for res in self._results if res.status == 'Passed')
    
    @property
    def total_tests(self) -> int:
        return len(self._results)


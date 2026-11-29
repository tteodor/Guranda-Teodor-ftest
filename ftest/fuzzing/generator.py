from typing import Any, List
from ftest.config import FuzzingConfig
import random
import string

class BoundDataGenerator:
    """Класс для генерации граничных значений"""
    @staticmethod
    def get_int_bound(config: FuzzingConfig) -> List[int]:
        return list(set([0, config.min_int, config.max_int]))
    
    @staticmethod
    def get_str_bound(config: FuzzingConfig) -> List[str]:
        return ["", " ", "Кириллица", "a" * config.str_max_len]
    
    @classmethod
    def get_list_bound(cls, config: FuzzingConfig) -> List[list]:
        return [[], [None], cls.get_int_bound(config)]
    
    @classmethod
    def get_dict_bound(cls, config: FuzzingConfig) -> List[dict]:
        return [{}, {None: None}, {cls.get_str_bound(config)[0]: cls.get_int_bound(config)[0]}]
    
    @classmethod
    def get_bound(cls, type_hint: Any, config: FuzzingConfig) -> List[Any]:
        """Общий метод для генерации у произвольного типа"""
        if type_hint is int or type_hint is float:
            return cls.get_int_bound(config)
        elif type_hint is str:
            return cls.get_str_bound(config)
        elif type_hint is list:
            return cls.get_list_bound(config)
        elif type_hint is dict:
            return cls.get_dict_bound(config)
        else:
            return [None]
    
    @classmethod
    def get_random_value(cls, type_hint: Any, config: FuzzingConfig) -> Any:
        """Генерирует случайное значение"""
        if type_hint is int:
            return random.randint(config.min_int, config.max_int)
        elif type_hint is str:
            length = random.randint(1, config.str_max_len)
            return "".join(random.choices(string.ascii_letters + string.digits, k=length))
        elif type_hint is list:
            length = random.randint(1, config.list_max_len)
            return [cls.get_random_value(int, config) for i in range(length)]
        return None


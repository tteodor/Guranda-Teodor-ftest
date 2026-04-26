from typing import Any, List

class BoundDataGenerator:
    """Класс для генерации граничных значений"""
    @staticmethod
    def get_int_bound() -> List[int]:
        return [0, 1, -1]
    
    @staticmethod
    def get_str_bound() -> List[str]:
        return ["", " ", "Кириллица"]
    
    @staticmethod
    def get_list_bound() -> List[list]:
        return [[], [None]]
    
    @staticmethod
    def get_dict_bound() -> List[dict]:
        return [{}, {None: None}]
    
    @classmethod
    def get_bound(cls, type_hint: Any) -> List[Any]:
        """Общий метод для генерации у произвольного типа"""
        if type_hint is int or type_hint is float:
            return cls.get_int_bound()
        elif type_hint is str:
            return cls.get_str_bound()
        elif type_hint is list:
            return cls.get_list_bound()
        elif type_hint is dict:
            reutrn cls.get_dict_bound()
        else:
            return [None]


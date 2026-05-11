from dataclasses import dataclass

@dataclass
class FuzzingConfig:
    min_int: int = -1000
    max_int: int = 1000
    str_max_len: int = 100
    list_max_len: int = 100
    use_random: bool = True
    max_runs: int = 50

@dataclass
class MutationConfig:
    arithmetic: bool = True
    comparisons: bool = True


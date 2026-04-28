from ftest import fuzzing
from ftest import mutation

@fuzzing()
def check_human_data(name: str, age: int) -> bool:
    if age <= 0:
        raise ValueError
    if name == "":
        raise ValueError
    return True

@mutation(
    tests = [{"first": 1, "second": 1}, {"first": 1, "second": -1}, {"first": 0, "second": 0}],
    expected_results = [3, 1, 1]
)
def one_plus_sum(first: int, second: int) -> int:
    return 1 + first + second


if __name__ == '__main__':
    print('Тест итерации 1: fuzzing')
    check_human_data("teodor", 17)

    print('\n=======================================\n')

    print('Тест итерации 1: mutation')
    one_plus_sum(1, 1)


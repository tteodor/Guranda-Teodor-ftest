from ftest import ftest_fuzzing, ftest_mutation, FuzzingConfig, TestRegistry
import logging

@ftest_fuzzing()
def check_human_data(name: str, age: int) -> bool:
    if age <= 0:
        raise ValueError
    if name == "":
        raise ValueError
    return True

@ftest_mutation(
    tests = [{"first": 1, "second": 1}, {"first": 1, "second": -1}, {"first": 0, "second": 0}],
    expected_results = [3, 1, 1]
)
def one_plus_sum(first: int, second: int) -> int:
    return 1 + first + second

def check_mult_properties(input: dict, result: int) -> bool:
    first = input['first']
    second = input['second']
    if first == 0 or second == 0:
        return result == 0
    elif (first > 0 and second > 0) or (first < 0 and second < 0):
        return result > 0
    else:
        return result == second * first

@ftest_fuzzing(config=FuzzingConfig(max_int=50, min_int=-20), check_func=check_mult_properties)
def bad_mult(first: int, second: int) -> int:
    if 1 < first < 10:
        return 0
    return first * second

if __name__ == '__main__':
    logging.basicConfig(filename='main_output.txt', level=logging.INFO, force=True)
    registry = TestRegistry()
    registry.run_all()


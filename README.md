# ftest

A small Python library of decorators for automated testing: **fuzzing** and **mutation testing**.
Individual course project (MIPT, Spring 2026). Author: Teodor Guranda.

## Features

### `@ftest_fuzzing`
- Reads the function's signature and type hints (`inspect`).
- Generates inputs: either all combinations of boundary values for each parameter, or random values (`FuzzingConfig`: ranges, number of runs).
- Optional `check_func(inputs, result)` oracle to check properties of the result.
- Logs every run together with its inputs, so failing cases are easy to find and rerun.

### `@ftest_mutation`
- Gets the function's source code and parses it into a concrete syntax tree (`libcst`).
- Creates a mutant by flipping operators: arithmetic (`+` ↔ `-`) and comparisons (`==` ↔ `!=`, `<` ↔ `>`).
- Runs the given test cases on the mutant and reports how many of them detect ("kill") it, which shows how strong the tests are.

## Example

```python
from ftest import ftest_fuzzing, ftest_mutation, FuzzingConfig, TestRegistry

def check_mult(inputs, result):
    a, b = inputs["first"], inputs["second"]
    return result == a * b

@ftest_fuzzing(config=FuzzingConfig(min_int=-20, max_int=50), check_func=check_mult)
def bad_mult(first: int, second: int) -> int:
    if 1 < first < 10:      # bug the fuzzer finds
        return 0
    return first * second

@ftest_mutation(
    tests=[{"first": 1, "second": 1}, {"first": 1, "second": -1}],
    expected_results=[3, 1],
)
def one_plus_sum(first: int, second: int) -> int:
    return 1 + first + second

TestRegistry().run_all()
```

Full example: `main.py`, its output: `main_output.txt`.

## Run

```bash
pip install -r requirements.txt
python3 main.py
```

Tests (pytest, 93% coverage):

```bash
python3 -m pytest --cov=ftest tests/
```

Docker:

```bash
docker compose up --build ftest_main       # run main.py
docker compose up --build ftest_coverage   # coverage report
```

Profiling results: `profiling.ipynb`.

## Structure

```
ftest/
  fuzzing/     decorator.py, generator.py   — input generation and fuzzing runs
  mutation/    decorator.py, transformer.py — libcst transformers and mutant execution
  registry.py  — registers decorated functions and runs all tasks
  config.py    — FuzzingConfig, MutationConfig
  reports.py   — test logs and console report
tests/         — pytest tests
```

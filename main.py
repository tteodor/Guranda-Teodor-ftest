from ftest import fuzzing

@fuzzing()
def check_human_data(name: str, age: int) -> bool:
    if age <= 0:
        raise ValueError
    if name == "":
        raise ValueError
    return True

if __name__ == '__main__':
    print('Тест итерации 1: fuzzing')
    check_human_data("teodor", 17)


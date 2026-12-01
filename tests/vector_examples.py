import json

from src.assembler import asm, asm_bytes
from src.interpreter import execute, save_dump

vector_address = 200
vector_size = 10

def create_program(vector):
    """Формирует команды обработки вектора."""
    if len(vector) != vector_size:
        raise ValueError("Вектор должен содержать 10 элементов")

    program = [{"op": "load", "b": 0, "c": vector_address}]

    for i in range(len(vector)):
        program.append({"op": "load", "b": 1, "c": vector[i]})
        program.append({"op": "write", "b": 1, "c": i, "d": 0})

    for i in range(len(vector)):
        program.append({
            "op": "load", "b": 2, "c": vector_address + i
        })
        program.append({"op": "read", "b": 2, "c": 3})
        program.append({"op": "not", "b": 3, "c": 2})

    return program

def run_example(number, vector):
    """Создает и выполняет тестовую программу."""
    program = create_program(vector)

    with open(f"tests/vector_{number}.json", "w", encoding="utf-8") as file:
        json.dump({"program": program}, file, indent=2)

    bytecode = asm_bytes(asm(program))

    with open(f"vector_{number}.bin", "wb") as file:
        file.write(bytecode)

    _, mem = execute(bytecode)
    end = vector_address + vector_size

    save_dump(mem, f"vector_{number}.csv", vector_address, end - 1)

    result = mem[vector_address:end]
    expected = [~value for value in vector]

    assert result == expected

    print(f"Пример {number}: {result}")
    print(f"Команд: {len(program)}, байт: {len(bytecode)}")

def practice():
    """Запускает три примера обработки векторов."""
    examples = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
        [255, 128, 64, 32, 16, 8, 4, 2, 1, 0]
    ]

    for number, vector in enumerate(examples, 1):
        run_example(number, vector)

    print("Все примеры выполнены успешно")

if __name__ == "__main__":
    practice()
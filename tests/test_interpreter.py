import csv
import json
import os

from src.assembler import asm, asm_bytes
from src.interpreter import decode, execute, save_dump

def read_program(filename):
    """Читает и ассемблирует тестовую программу."""
    with open(filename, encoding="utf-8") as file:
        data = json.load(file)

    return asm_bytes(asm(data["program"]))

def test_decode():
    """Проверяет декодирование команд."""
    cmd = int.from_bytes(bytes([0x11, 0x4F, 0x04]), "little")
    assert decode(cmd) == {"A": 1, "B": 17, "C": 551}

    cmd = int.from_bytes(bytes([0xF5, 0x0A, 0x00]), "little")
    assert decode(cmd) == {"A": 5, "B": 15, "C": 5}

    cmd = int.from_bytes(bytes([0x80, 0x1B, 0x2C]), "little")
    assert decode(cmd) == {"A": 0, "B": 24, "C": 13, "D": 11}

    cmd = int.from_bytes(bytes([0x0F, 0x10, 0x00]), "little")
    assert decode(cmd) == {"A": 15, "B": 0, "C": 8}

def check_dump(mem):
    """Проверяет содержимое CSV-файла."""
    save_dump(mem, "test_dump.csv", 200, 202)

    with open("test_dump.csv", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    os.remove("test_dump.csv")

    assert rows == [
        ["address", "value"],
        ["200", "10"],
        ["201", "20"],
        ["202", "30"]
    ]


def test_copy():
    """Проверяет копирование массива и общую память."""
    bytecode = read_program("tests/copy_array.json")
    reg, mem = execute(bytecode)

    expected_size = 51
    expected_value = 30

    assert len(bytecode) == expected_size
    assert reg[4] == expected_value
    assert mem[:len(bytecode)] == list(bytecode)
    assert mem[100:103] == [10, 20, 30]
    assert mem[200:203] == [10, 20, 30]

    check_dump(mem)

def test_not():
    """Проверяет побитовое НЕ."""
    bytecode = read_program("tests/not_test.json")
    _, mem = execute(bytecode)

    assert mem[200:203] == [-11, -1, -256]

def practice():
    """Запускает проверки интерпретатора."""
    test_decode()
    test_copy()
    test_not()
    print("Все тесты интерпретатора пройдены")

if __name__ == "__main__":
    practice()
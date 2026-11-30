import json

from src.assembler import asm, asm_bytes
from src.assembler import asm_const, asm_read, asm_write, asm_not
from src.assembler import encode_const, encode_read
from src.assembler import encode_write, encode_not

def test_fields():
    """Проверяет промежуточное представление команд."""
    assert asm_const(17, 551) == {"A": 1, "B": 17, "C": 551}
    assert asm_read(15, 5) == {"A": 5, "B": 15, "C": 5}
    assert asm_write(24, 13, 11) == {"A": 0, "B": 24, "C": 13, "D": 11}
    assert asm_not(0, 8) == {"A": 15, "B": 0, "C": 8}

def test_encoding():
    """Проверяет машинный код по спецификации."""
    assert list(encode_const(17, 551)) == [0x11, 0x4F, 0x04]
    assert list(encode_read(15, 5)) == [0xF5, 0x0A, 0x00]
    assert list(encode_write(24, 13, 11)) == [0x80, 0x1B, 0x2C]
    assert list(encode_not(0, 8)) == [0x0F, 0x10, 0x00]

def test_program():
    """Проверяет ассемблирование программы из JSON."""
    with open("tests/specification.json", encoding="utf-8") as file:
        data = json.load(file)

    result = asm(data["program"])
    mass = asm_bytes(result)

    expected = [
        {"A": 1, "B": 17, "C": 551},
        {"A": 5, "B": 15, "C": 5},
        {"A": 0, "B": 24, "C": 13, "D": 11},
        {"A": 15, "B": 0, "C": 8}
    ]

    assert result == expected
    assert list(mass) == [
        0x11, 0x4F, 0x04,
        0xF5, 0x0A, 0x00,
        0x80, 0x1B, 0x2C,
        0x0F, 0x10, 0x00
    ]

def practice():
    """Запускает проверки ассемблера."""
    test_fields()
    test_encoding()
    test_program()
    print("Все тесты ассемблера пройдены")

if __name__ == "__main__":
    practice()
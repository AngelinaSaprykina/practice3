import argparse
import csv

from src.assembler import mask, command_size
from src.assembler import op_load, op_read, op_write, op_not

register_count = 32
memory_size = 65536
min_address = 0
no_remainder = 0

def decode(cmd):
    """Извлекает поля машинной команды."""
    a = cmd & mask(4)
    b = (cmd >> 4) & mask(5)

    if a == op_load:
        c = (cmd >> 9) & mask(15)
        return {"A": a, "B": b, "C": c}

    if a in (op_read, op_not):
        c = (cmd >> 9) & mask(5)
        return {"A": a, "B": b, "C": c}

    if a == op_write:
        c = (cmd >> 9) & mask(9)
        d = (cmd >> 18) & mask(5)
        return {"A": a, "B": b, "C": c, "D": d}

    raise ValueError(f"Неизвестный код команды: {a}")

def check_address(address, mem):
    """Проверяет допустимость адреса памяти."""
    if address < min_address or address >= len(mem):
        raise ValueError(f"Недопустимый адрес памяти: {address}")

def execute(bytecode):
    """Загружает программу в память и выполняет команды."""
    if len(bytecode) % command_size != no_remainder:
        raise ValueError("В файле есть неполная команда")
    if len(bytecode) > memory_size:
        raise ValueError("Программа не помещается в память")

    reg = [0] * register_count
    mem = [0] * memory_size
    mem[:len(bytecode)] = bytecode

    for i in range(0, len(bytecode), command_size):
        cmd = bytes(mem[i:i + command_size])
        cmd = int.from_bytes(cmd, "little")
        fields = decode(cmd)
        op = fields["A"]
        b = fields["B"]
        c = fields["C"]

        if op == op_load:
            reg[b] = c
        if op == op_read:
            check_address(reg[b], mem)
            reg[c] = mem[reg[b]]
        if op == op_write:
            d = fields["D"]
            addr = reg[d] + c
            check_address(addr, mem)
            mem[addr] = reg[b]
        if op == op_not:
            check_address(reg[c], mem)
            mem[reg[c]] = ~reg[b]

    return reg, mem

def save_dump(mem, filename, start, end):
    """Сохраняет содержимое памяти в CSV."""
    check_address(start, mem)
    check_address(end, mem)

    if end < start:
        raise ValueError("Неверный диапазон адресов памяти")

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])
        for i in range(start, end + 1):
            writer.writerow([i, mem[i]])

def main():
    """Запускает интерпретатор."""
    parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    args = parser.parse_args()

    try:
        with open(args.input, "rb") as file:
            bytecode = file.read()
        _, mem = execute(bytecode)
        save_dump(mem, args.output, args.start, args.end)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print("Выполнено команд:", len(bytecode) // command_size)
    print("Дамп памяти сохранен:", args.output)

if __name__ == "__main__":
    main()
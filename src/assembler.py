op_write = 0
op_load = 1
op_read = 5
op_not = 15

command_size = 3
min_value = 0

def mask(n):
    """Создает двоичную маску из n единиц."""
    return 2 ** n - 1

def check_value(value, bits):
    """Проверяет тип и разрядность поля команды."""
    if type(value) is not int:
        raise ValueError("Значение должно быть целым числом")
    if value < min_value or value > mask(bits):
        raise ValueError("Значение выходит за размер поля")

def asm_const(b, c):
    """Загрузка константы."""
    check_value(b, 5)
    check_value(c, 15)
    return {"A": op_load, "B": b, "C": c}

def asm_read(b, c):
    """Чтение значения из памяти."""
    check_value(b, 5)
    check_value(c, 5)
    return {"A": op_read, "B": b, "C": c}

def asm_write(b, c, d):
    """Запись значения в память."""
    check_value(b, 5)
    check_value(c, 9)
    check_value(d, 5)
    return {"A": op_write, "B": b, "C": c, "D": d}

def asm_not(b, c):
    """Побитовое НЕ."""
    check_value(b, 5)
    check_value(c, 5)
    return {"A": op_not, "B": b, "C": c}

def asm(program):
    """Переводит команды в промежуточное представление."""
    result = []

    for cmd in program:
        op = cmd["op"]

        if op == "load":
            fields = asm_const(cmd["b"], cmd["c"])
        elif op == "read":
            fields = asm_read(cmd["b"], cmd["c"])
        elif op == "write":
            fields = asm_write(cmd["b"], cmd["c"], cmd["d"])
        elif op == "not":
            fields = asm_not(cmd["b"], cmd["c"])
        else:
            raise ValueError(f"Неизвестная команда: {op}")

        result.append(fields)

    return result

def encode_const(b, c):
    """Переводит загрузку константы в байты."""
    cmd = op_load
    cmd |= (b & mask(5)) << 4
    cmd |= (c & mask(15)) << 9
    return cmd.to_bytes(command_size, "little")

def encode_read(b, c):
    """Переводит чтение из памяти в байты."""
    cmd = op_read
    cmd |= (b & mask(5)) << 4
    cmd |= (c & mask(5)) << 9
    return cmd.to_bytes(command_size, "little")

def encode_write(b, c, d):
    """Переводит запись в память в байты."""
    cmd = op_write
    cmd |= (b & mask(5)) << 4
    cmd |= (c & mask(9)) << 9
    cmd |= (d & mask(5)) << 18
    return cmd.to_bytes(command_size, "little")

def encode_not(b, c):
    """Переводит побитовое НЕ в байты."""
    cmd = op_not
    cmd |= (b & mask(5)) << 4
    cmd |= (c & mask(5)) << 9
    return cmd.to_bytes(command_size, "little")

def asm_bytes(program):
    """Формирует машинный код программы."""
    mass = b""

    for cmd in program:
        if cmd["A"] == op_load:
            mass += encode_const(cmd["B"], cmd["C"])
        elif cmd["A"] == op_read:
            mass += encode_read(cmd["B"], cmd["C"])
        elif cmd["A"] == op_write:
            mass += encode_write(cmd["B"], cmd["C"], cmd["D"])
        elif cmd["A"] == op_not:
            mass += encode_not(cmd["B"], cmd["C"])
        else:
            raise ValueError("Неизвестный код команды")

    return mass
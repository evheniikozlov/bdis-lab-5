ALPHABET = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя"
MAX_LEN = 15


def name_hash(name):
    word = name.lower()
    if not 1 <= len(word) <= MAX_LEN:
        raise ValueError(f"довжина імені має бути від 1 до {MAX_LEN}: {name!r}")
    code = 0
    for position in range(MAX_LEN):
        number = 0
        if position < len(word):
            letter = word[position]
            if letter not in ALPHABET:
                raise ValueError(f"недопустимий символ {letter!r} в імені {name!r}")
            number = ALPHABET.index(letter) + 1
        code = code * 100 + number
    return code

def hash_to_word(code):
    digits = f"{code:0{2 * MAX_LEN}d}"
    word = ""
    for position in range(MAX_LEN):
        number = int(digits[2 * position:2 * position + 2])
        if number > 0:
            word += ALPHABET[number - 1]
    return word

if __name__ == "__main__":
    names = ["Ян", "Іваненко", "Бойченко", "Євтушенко", "Бойко"]
    for name in sorted(names, key=name_hash):
        print(f"{name:10} {name_hash(name):030d}")

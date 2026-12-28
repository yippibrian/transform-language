"""Walk around a hexagon. Run python3 -m contact.first_word."""
from .rolling import word, join, read

H = "ABCDEF"  # Heading v1, sixth-turns
K = "pqrst"   # Count v1, contacts modulo five


def encode(w):
    _, h, k = w
    return H[h % 6] + K[k % 5]


def combine(a, b):
    return (H[(H.index(a[0]) + H.index(b[0])) % 6] +
            K[(K.index(a[1]) + K.index(b[1])) % 5])


def phase(a):
    return (5 * H.index(a[0]) + 6 * K.index(a[1])) % 30


def walk():
    print("Compare 3, 5, 6 and 30 steps. A matching word cannot recover the walk.")
    state = word([])
    letters = encode(state)
    while True:
        p, h, side, _, spin, gear = read(state)
        if letters != encode(state) or phase(letters) != gear:
            raise ArithmeticError("engine disagreement")
        print(f"\n{state[2]} steps | vertex {p} | heading {h}/6 | side {('AB', 'BC', 'CA')[side]} | spin {spin}/6 turns")
        print(f"{letters} = ({H.index(letters[0])},{K.index(letters[1])})"
              f" | gear {gear}/30 turns | heading alone shows {letters[0]}")
        try:
            command = input("Enter = one side, 3 or 5 = steps, 6 = lap, 0 = reset, q = quit > ").strip()
        except EOFError:
            break
        if command == "q":
            break
        if command == "0":
            state = word([])
            letters = encode(state)
        elif command in ("", "1", "3", "5", "6"):
            segment = word([1] * int(command or 1))
            result = combine(letters, encode(segment))
            print(f"{letters} + {encode(segment)} = {result}")
            letters = result
            state = join(state, segment)


if __name__ == "__main__":
    walk()

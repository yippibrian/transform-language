from .words import Letter, encode, context, evaluate, ROLES, shape, transfer

atom = Letter(("atom", 1), 5)
wheel = encode((2, 1, 0, 5, 2, 1))
for role in ROLES:
    c = context(wheel, role)
    result = evaluate(c, atom)
    print(atom, role, hex(c), shape(result) if role == "expand" else result)
print("Exact transfer", transfer(Letter(("point", 1, wheel), 5), result))

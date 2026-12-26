from .panel import Chain

for m in (1127, 1126):
    c = Chain([m])
    print("mask", m, "word", hex(c.words[0]), "before", c.answer)
    c.delete(0, (0, 1))
    print("after deleting 0→1", c.answer)

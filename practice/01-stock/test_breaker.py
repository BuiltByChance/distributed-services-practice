from catalog import Breaker

clock = [10.0]
b = Breaker(lambda: clock[0])
calls = []

def timeout():
    calls.append("upstream")
    raise TimeoutError()

assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "open")
assert len(calls) == 2
clock[0] += 3.1
assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "open")
clock[0] += 3.1
assert b.read(lambda: {"left": 0}) == ({"left": 0}, "fresh")
assert b.failures == 0
print("closed -> open -> probe failed -> open -> recovered")

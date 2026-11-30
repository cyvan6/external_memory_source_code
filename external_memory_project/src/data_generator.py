"""Create reproducible integer datasets for external-memory experiments."""
import random

def generate_integer_file(path: str, count: int, seed: int = 42,
                          lower: int = 0, upper: int | None = None):
    if count < 0:
        raise ValueError("count cannot be negative")
    upper = upper if upper is not None else max(count * 20, 1)
    rng = random.Random(seed)
    with open(path, "w", encoding="utf-8") as output:
        for _ in range(count):
            output.write(f"{rng.randint(lower, upper)}\n")

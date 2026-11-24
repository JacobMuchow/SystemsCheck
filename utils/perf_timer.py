import time
from contextlib import contextmanager


@contextmanager
def perf_timer(label: str):
    start = time.perf_counter()
    print(f"{label} start.")

    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"{label} end. Elapsed: {elapsed_ms:.3f} ms")

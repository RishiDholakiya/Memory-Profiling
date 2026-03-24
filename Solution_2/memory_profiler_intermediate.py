"""
memory_profiler_intermediate.py

An improved memory profiling module using decorators for automatic profiling.
"""

import tracemalloc
import time
from functools import wraps


def memory_profile(func):
    """
    Decorator to profile memory usage of any function.

    Purpose:
        Automatically measure memory usage of a function without modifying its logic.

    Parameters:
        func (callable): Function to be profiled

    Returns:
        callable: Wrapped function with memory profiling

    How it works:
        1. Starts tracemalloc before function execution
        2. Executes the function
        3. Captures memory usage after execution
        4. Prints memory stats
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        tracemalloc.start()
        start_time = time.time()

        result = func(*args, **kwargs)

        current, peak = tracemalloc.get_traced_memory()
        snapshot = tracemalloc.take_snapshot()
        top_stats = snapshot.statistics('lineno')

        end_time = time.time()

        print(f"\n=== Profiling: {func.__name__} ===")
        print(f"Execution Time: {end_time - start_time:.4f} sec")
        print(f"Current Memory: {current / 10**6:.4f} MB")
        print(f"Peak Memory: {peak / 10**6:.4f} MB")

        print("\nTop 3 Memory Lines:")
        for stat in top_stats[:3]:
            print(stat)

        tracemalloc.stop()

        return result

    return wrapper
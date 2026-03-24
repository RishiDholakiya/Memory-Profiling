"""
memory_profiler_basic.py

A simple and beginner-friendly memory profiling module using tracemalloc.
This module can be used with any Python script without modifying existing logic.
"""

import tracemalloc
import time


def start_profiling():
    """
    Starts memory tracking.

    Purpose:
        Initializes tracemalloc to start tracking memory allocations.

    Parameters:
        None

    Returns:
        float: Start time of profiling

    How it works:
        1. Starts tracemalloc (Python's built-in memory tracking tool)
        2. Records the start time for execution tracking
    """
    tracemalloc.start()
    return time.time()


def stop_profiling(start_time):
    """
    Stops memory tracking and prints memory usage details.

    Purpose:
        Captures memory usage statistics and execution time.

    Parameters:
        start_time (float): Time when profiling started

    Returns:
        None

    How it works:
        1. Takes a snapshot of memory allocations
        2. Calculates execution time
        3. Retrieves top memory-consuming lines
        4. Displays results
    """
    current, peak = tracemalloc.get_traced_memory()
    snapshot = tracemalloc.take_snapshot()
    top_stats = snapshot.statistics('lineno')

    end_time = time.time()

    print("\n===== MEMORY PROFILING RESULT =====")
    print(f"Execution Time: {end_time - start_time:.4f} seconds")
    print(f"Current Memory Usage: {current / 10**6:.4f} MB")
    print(f"Peak Memory Usage: {peak / 10**6:.4f} MB")

    print("\nTop 5 Memory Consuming Lines:")
    for stat in top_stats[:5]:
        print(stat)

    tracemalloc.stop()
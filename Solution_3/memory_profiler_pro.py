"""
memory_profiler_pro.py

Production-ready memory profiling module.

Features:
- Context manager support
- Decorator support
- Configurable output
- Logging support
"""

import tracemalloc
import time
import logging
from functools import wraps


class MemoryProfiler:
    """
    A production-ready memory profiling utility.

    Purpose:
        Provides flexible memory profiling using:
        - Context manager
        - Decorator

    Attributes:
        name (str): Name of profiling session
        logger (logging.Logger): Logger instance

    How it works:
        1. Starts tracemalloc
        2. Tracks execution time
        3. Captures memory snapshot
        4. Logs or prints results
    """

    def __init__(self, name="MemoryProfile", log_to_file=False):
        """
        Initializes the profiler.

        Parameters:
            name (str): Name of profiling session
            log_to_file (bool): Whether to log output to file
        """
        self.name = name
        self.start_time = None

        if log_to_file:
            logging.basicConfig(
                filename='memory_profile.log',
                level=logging.INFO,
                format='%(asctime)s - %(message)s'
            )
            self.logger = logging.getLogger()
        else:
            self.logger = None

    def __enter__(self):
        """
        Starts profiling when entering context.

        Returns:
            MemoryProfiler instance
        """
        tracemalloc.start()
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Stops profiling and outputs results.

        Parameters:
            exc_type, exc_val, exc_tb: Exception details
        """
        current, peak = tracemalloc.get_traced_memory()
        snapshot = tracemalloc.take_snapshot()
        top_stats = snapshot.statistics('lineno')

        end_time = time.time()

        result = (
            f"\n=== {self.name} ===\n"
            f"Execution Time: {end_time - self.start_time:.4f} sec\n"
            f"Current Memory: {current / 10**6:.4f} MB\n"
            f"Peak Memory: {peak / 10**6:.4f} MB\n"
        )

        if self.logger:
            self.logger.info(result)
        else:
            print(result)

        print("Top 5 Memory Lines:")
        for stat in top_stats[:5]:
            print(stat)

        tracemalloc.stop()


def profile_function(func):
    """
    Decorator for profiling functions.

    Parameters:
        func (callable): Function to profile

    Returns:
        callable

    How it works:
        Wraps function execution inside MemoryProfiler context
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        with MemoryProfiler(name=func.__name__):
            return func(*args, **kwargs)

    return wrapper
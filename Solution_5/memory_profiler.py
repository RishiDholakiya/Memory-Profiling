"""
memory_profiler_pro.py

A production-ready memory profiling and leak detection module.

This module provides:
--------------------
1. Memory tracking using Python's built-in tracemalloc
2. Periodic memory snapshot collection
3. Memory leak detection via snapshot comparison
4. Identification of exact file and line causing memory growth
5. Filtering of Python internal libraries for clean output
6. Easy usage via context manager (with statement)

Key Idea:
---------
We capture memory snapshots over time and compare the first and last snapshot.
If memory increases continuously, it may indicate a memory leak.

Author: Your Name
"""

# ---------------------- IMPORTS ----------------------

import tracemalloc      # Tracks memory allocation in Python
import time             # Used for time tracking and delays
import threading        # Used to run background memory tracking
from functools import wraps  # Used for decorator support


# ---------------------- MAIN CLASS ----------------------

class MemoryProfiler:
    """
    MemoryProfiler is a context manager that tracks memory usage
    and detects possible memory leaks.

    Usage Example:
    --------------
    with MemoryProfiler("My Program", interval=2):
        run_my_code()

    Attributes:
    -----------
    name : str
        Name of the profiling session (for display)

    interval : int
        Time interval (in seconds) between memory snapshots

    snapshots : list
        Stores memory snapshots captured over time

    running : bool
        Controls the background thread

    start_time : float
        Records when profiling started

    thread : threading.Thread
        Background thread that captures snapshots
    """

    def __init__(self, name="Memory Profile", interval=5):
        """
        Initialize the MemoryProfiler.

        Parameters:
        -----------
        name : str
            Label for the profiling session (helps identify output)

        interval : int
            Time gap (in seconds) between memory snapshots

        How it works:
        -------------
        - Initializes storage for snapshots
        - Sets tracking interval
        - Prepares thread control flag
        """

        self.name = name
        self.interval = interval
        self.snapshots = []     # List to store memory snapshots
        self.running = True     # Flag to control tracking loop
        self.start_time = None
        self.thread = None

    # ---------------------- CONTEXT MANAGER START ----------------------

    def __enter__(self):
        """
        Start memory profiling.

        Automatically called when entering 'with' block.

        Steps:
        ------
        1. Start tracemalloc (begin tracking memory)
        2. Record start time
        3. Start background thread to capture snapshots
        """

        tracemalloc.start()  # Start memory tracking

        self.start_time = time.time()  # Record start time

        # Create background thread for snapshot tracking
        self.thread = threading.Thread(target=self._track_memory)

        self.thread.start()  # Start thread

        return self

    # ---------------------- BACKGROUND TRACKING ----------------------

    def _track_memory(self):
        """
        Continuously capture memory snapshots at fixed intervals.

        This runs in a separate thread.

        Steps:
        ------
        1. Take snapshot using tracemalloc
        2. Store snapshot in list
        3. Sleep for defined interval
        4. Repeat until stopped
        """

        while self.running:
            snapshot = tracemalloc.take_snapshot()  # Capture memory state
            self.snapshots.append(snapshot)         # Store snapshot
            time.sleep(self.interval)               # Wait before next snapshot

    # ---------------------- CONTEXT MANAGER END ----------------------

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Stop profiling and analyze results.

        Automatically called when exiting 'with' block.

        Steps:
        ------
        1. Stop background tracking
        2. Wait for thread to finish
        3. Calculate execution time
        4. Perform leak analysis
        5. Stop tracemalloc
        """

        self.running = False          # Stop tracking loop
        self.thread.join()            # Wait for thread to finish

        end_time = time.time()        # Record end time

        print(f"\n=== {self.name} ===")
        print(f"Execution Time: {end_time - self.start_time:.2f} seconds")

        # Perform memory leak analysis
        self._analyze_leak()

        tracemalloc.stop()           # Stop memory tracking

    # ---------------------- LEAK ANALYSIS ----------------------

    def _analyze_leak(self):
        """
        Analyze memory growth and detect possible leaks.

        Steps:
        ------
        1. Compare first and last memory snapshots
        2. Calculate total memory growth
        3. Identify top lines responsible for growth
        4. Filter out Python internal files
        """

        print("\n🔍 Memory Leak Analysis:")

        # Ensure we have enough data
        if len(self.snapshots) < 2:
            print("Not enough data to analyze memory growth.")
            return

        # First snapshot (initial state)
        first_snapshot = self.snapshots[0]

        # Last snapshot (final state)
        last_snapshot = self.snapshots[-1]

        # Compare snapshots line-by-line
        stats = last_snapshot.compare_to(first_snapshot, 'lineno')

        # Calculate total memory growth
        total_growth = sum(stat.size_diff for stat in stats)

        print(f"Total Memory Growth: {total_growth / (1024 * 1024):.4f} MB")

        print("\nTop Memory Increasing Lines (Your Code Only):")

        found = False  # Flag to check if any user code is found

        for stat in stats:
            frame = stat.traceback[0]  # Get top frame (most relevant)
            filename = frame.filename
            lineno = frame.lineno

            # FILTER: ignore Python internal libraries
            if "site-packages" in filename or "Lib" in filename:
                continue

            found = True

            print("\n-----------------------------------")
            print(f"File        : {filename}")
            print(f"Line Number : {lineno}")
            print(f"Memory Diff : {stat.size_diff / 1024:.2f} KB")
            print("-----------------------------------")

        if not found:
            print("No significant memory growth detected in user code.")

    # ---------------------- DECORATOR SUPPORT ----------------------

def profile_function(func):
    """
    Decorator to profile memory usage of a function.

    Parameters:
    -----------
    func : callable
        Function to be wrapped

    Returns:
    --------
    callable
        Wrapped function with memory profiling

    How it works:
    -------------
    - Wraps function execution inside MemoryProfiler
    - Automatically starts and stops profiling
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        with MemoryProfiler(name=func.__name__):
            return func(*args, **kwargs)

    return wrapper
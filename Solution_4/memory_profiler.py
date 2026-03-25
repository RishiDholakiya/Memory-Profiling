"""
memory_profiler_pro.py

A production-ready memory profiling module with memory leak detection.

This module is designed to be:
✔ Generic (works with any Python script)
✔ Reusable (no dependency on project-specific code)
✔ Non-intrusive (no modification required inside business logic)
✔ Insightful (detects memory leaks using snapshot comparison)

Core Features:
--------------
1. Tracks memory usage using tracemalloc
2. Captures memory snapshots periodically
3. Detects memory growth (possible memory leaks)
4. Identifies top lines responsible for memory increase
5. Supports context manager usage (with statement)
6. Optional decorator support

Author: Your Name
"""

# ---------------------- IMPORTS ----------------------

import tracemalloc     # Built-in module for tracking memory allocations
import time            # Used for measuring execution time and delays
import threading       # Used to run background memory tracking
from functools import wraps  # Used for decorator implementation


# ---------------------- MAIN CLASS ----------------------

class MemoryProfiler:
    """
    MemoryProfiler class for tracking memory usage and detecting leaks.

    This class works as a context manager and can be used with a 'with' statement.

    Example:
    --------
    with MemoryProfiler("My Program"):
        run_my_code()

    Attributes:
    -----------
    name : str
        Name of the profiling session (for display/logging)

    interval : int
        Time interval (in seconds) between memory snapshots

    snapshots : list
        Stores memory snapshots captured over time

    running : bool
        Flag to control background snapshot collection

    start_time : float
        Time when profiling started

    thread : threading.Thread
        Background thread for periodic snapshot capture
    """

    def __init__(self, name="Memory Profile", interval=5):
        """
        Initialize the MemoryProfiler.

        Parameters:
        -----------
        name : str
            A label for the profiling session (helps identify output)

        interval : int
            Time interval (seconds) between memory snapshots

        How it works:
        -------------
        - Initializes storage for snapshots
        - Sets interval for tracking memory
        - Prepares control flag for background thread
        """

        self.name = name                  # Store session name
        self.interval = interval          # Snapshot interval
        self.snapshots = []               # List to store memory snapshots
        self.running = True               # Control flag for thread
        self.start_time = None            # Will store start time
        self.thread = None                # Background thread

    # ---------------------- CONTEXT MANAGER START ----------------------

    def __enter__(self):
        """
        Start memory profiling.

        This method is automatically called when entering the 'with' block.

        Steps:
        ------
        1. Start tracemalloc (begin memory tracking)
        2. Record start time
        3. Start background thread to capture snapshots periodically

        Returns:
        --------
        self : MemoryProfiler instance
        """

        # Start tracking memory allocations
        tracemalloc.start()

        # Record start time
        self.start_time = time.time()

        # Create background thread for periodic memory tracking
        self.thread = threading.Thread(target=self._track_memory)

        # Start the thread
        self.thread.start()

        return self

    # ---------------------- BACKGROUND MEMORY TRACKING ----------------------

    def _track_memory(self):
        """
        Continuously capture memory snapshots at fixed intervals.

        This runs in a separate thread.

        Steps:
        ------
        1. Take snapshot using tracemalloc
        2. Store snapshot in list
        3. Sleep for defined interval
        4. Repeat until profiling stops
        """

        while self.running:
            # Capture snapshot of current memory allocations
            snapshot = tracemalloc.take_snapshot()

            # Store snapshot for later comparison
            self.snapshots.append(snapshot)

            # Wait for the next interval
            time.sleep(self.interval)

    # ---------------------- CONTEXT MANAGER END ----------------------

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Stop memory profiling and analyze results.

        This method is automatically called when exiting the 'with' block.

        Steps:
        ------
        1. Stop background thread
        2. Calculate execution time
        3. Analyze memory growth (leak detection)
        4. Stop tracemalloc
        """

        # Stop snapshot collection
        self.running = False

        # Wait for background thread to finish
        self.thread.join()

        # Record end time
        end_time = time.time()

        # Display execution summary
        print(f"\n=== {self.name} ===")
        print(f"Execution Time: {end_time - self.start_time:.2f} seconds")

        # Analyze memory growth
        self._analyze_leak()

        # Stop memory tracking
        tracemalloc.stop()

    # ---------------------- LEAK ANALYSIS ----------------------

    def _analyze_leak(self):
        """
        Analyze memory growth between first and last snapshot.

        Purpose:
        --------
        Detect whether memory usage has increased significantly,
        which may indicate a memory leak.

        Steps:
        ------
        1. Compare first and last snapshots
        2. Calculate total memory growth
        3. Identify top lines contributing to memory increase
        """

        print("\n🔍 Memory Leak Analysis:")

        # Ensure we have enough snapshots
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

        # Show top 5 lines contributing to growth
        print("\nTop 5 Memory Increasing Lines:")
        for stat in stats[:5]:
            print(stat)


# ---------------------- DECORATOR SUPPORT ----------------------

def profile_function(func):
    """
    Decorator to profile memory usage of a function.

    Parameters:
    -----------
    func : callable
        Function to be wrapped with memory profiling

    Returns:
    --------
    callable
        Wrapped function with profiling enabled

    How it works:
    -------------
    - Wraps function execution inside MemoryProfiler
    - Automatically starts and stops profiling
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        # Use MemoryProfiler as context manager
        with MemoryProfiler(name=func.__name__):
            return func(*args, **kwargs)

    return wrapper
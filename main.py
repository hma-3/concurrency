import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import reduce


def print_task_header(task_number, title: str) -> None:
    """Print a clear section header for each task."""
    print(f"\nTask {task_number}. {title}")
    print("-" * 60)


def measure_execution_time(function_to_run, *args, **kwargs):
    """Run a function and return (result, elapsed_seconds)."""
    start_time = time.perf_counter()
    result = function_to_run(*args, **kwargs)
    elapsed_seconds = time.perf_counter() - start_time
    return result, elapsed_seconds


# --- Task 1 and Task 2: Race condition and lock ---

counter = 0
counter_lock = threading.Lock()


def increment_counter_without_lock() -> None:
    global counter
    for _ in range(100_000):
        counter += 1


def increment_counter_with_lock() -> None:
    global counter
    for _ in range(100_000):
        # Lock guarantees that only one thread updates counter at a time.
        with counter_lock:
            counter += 1


def run_two_threads(worker_function) -> int:
    global counter
    counter = 0
    first_thread = threading.Thread(target=worker_function)
    second_thread = threading.Thread(target=worker_function)

    first_thread.start()
    second_thread.start()
    first_thread.join()
    second_thread.join()
    return counter


# --- Task 3: No mutable global state ---

def increment(value: int) -> int:
    return value + 1


# --- Task 4 and Task 5: Parallel processing and parallel map ---

def square(value: int) -> int:
    return value * value


def parallel_map(function_to_apply, data, max_workers=None):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        return list(executor.map(function_to_apply, data))


# --- Task 7: CPU-bound task ---

def heavy_task(x):
    total = 0
    for i in range(10_000_000):
        total += i * x
    return total


def run_heavy_tasks_sequential(data):
    return [heavy_task(value) for value in data]


def run_heavy_tasks_thread_pool(data):
    with ThreadPoolExecutor() as executor:
        return list(executor.map(heavy_task, data))


def run_heavy_tasks_process_pool(data):
    with ProcessPoolExecutor() as executor:
        return list(executor.map(heavy_task, data))


# --- Task 8 and Task 9: Pipeline ---

def pipeline(data, steps):
    result = data
    for step_function in steps:
        result = step_function(result)
    return result


# --- Task 10: Safe parallel execution ---

def risky(x):
    if x == 0:
        raise ValueError("Division by zero is not allowed for risky()")
    return 10 / x


def run_safely(function_to_run, value):
    try:
        return True, function_to_run(value)
    except Exception as error:
        return False, f"{type(error).__name__}: {error}"


def safe_parallel_map(function_to_apply, data, max_workers=None):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(run_safely, function_to_apply, item) for item in data]
        return [future.result() for future in futures]


# --- Task 11: Transaction processing helpers ---

def is_valid_transaction(transaction_amount: int) -> bool:
    # Example rule: keep only even transactions.
    return transaction_amount % 2 == 0


def apply_transaction_fee(transaction_amount: int) -> float:
    # Example transformation: apply 2% fee.
    return transaction_amount * 1.02


# --- Task 12: API simulation ---

def fetch_data(x):
    time.sleep(1)
    return x


def fetch_sequential(data):
    return [fetch_data(item) for item in data]


def fetch_parallel(data, max_workers=None):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        return list(executor.map(fetch_data, data))


def main() -> None:
    # Task 1
    print_task_header(1, "Race condition")
    expected_result = 200_000
    runs_count = 5
    race_results = []
    for run_number in range(1, runs_count + 1):
        current_result = run_two_threads(increment_counter_without_lock)
        race_results.append(current_result)
        print(f"Run {run_number}: counter = {current_result} (expected {expected_result})")

    print("\nWhy can the result be wrong?")
    print("- counter += 1 is not one atomic machine-level operation.")
    print("- Two threads can read and write the same value at nearly the same time.")
    print("\nWhat is a race condition?")
    print("- A race condition is a bug where final output depends on thread timing.")
    print("- If timing changes, the result can also change.")

    # Task 2
    print_task_header(2, "Fix race condition with Lock")
    locked_results = []
    for run_number in range(1, runs_count + 1):
        current_result = run_two_threads(increment_counter_with_lock)
        locked_results.append(current_result)
        print(f"Run {run_number}: counter = {current_result} (expected {expected_result})")

    print("\nWhy does lock fix this?")
    print("- Lock makes counter update a critical section (one thread at a time).")
    print("- So updates are not lost.")
    print("\nWhat are the disadvantages?")
    print("- Threads wait for each other (contention).")
    print("- Too many locks can reduce performance and increase complexity.")

    # Task 3
    print_task_header(3, "No mutable global state")
    values = [1, 2, 3, 4, 5]
    incremented_values = list(map(increment, values))
    print("Original values:", values)
    print("After increment:", incremented_values)
    print("Global counter was not used.")

    # Task 4
    print_task_header(4, "Parallel processing without shared state")
    data = [1, 2, 3, 4, 5]
    squared_parallel = parallel_map(square, data)
    print("Input data:", data)
    print("Squared in parallel:", squared_parallel)

    # Task 5
    print_task_header(5, "Custom parallel_map")
    task5_input = [10, 20, 30, 40]
    task5_output = parallel_map(lambda x: x + 5, task5_input)
    print("Input:", task5_input)
    print("parallel_map(lambda x: x + 5, input):", task5_output)

    # Task 6
    print_task_header(6, "Time comparison: map vs parallel_map")
    big_data = range(1_000_000)

    _, regular_map_time = measure_execution_time(lambda: list(map(increment, big_data)))
    _, parallel_map_time = measure_execution_time(lambda: parallel_map(increment, big_data))

    print(f"Regular map time:  {regular_map_time:.4f} seconds")
    print(f"Parallel map time: {parallel_map_time:.4f} seconds")
    print("For this simple operation, regular map is often faster due to lower overhead.")

    # Task 7
    print_task_header(7, "CPU-bound: sequential vs ThreadPool vs ProcessPool")
    heavy_input = [1, 2, 3, 4]

    _, sequential_time = measure_execution_time(run_heavy_tasks_sequential, heavy_input)
    _, thread_pool_time = measure_execution_time(run_heavy_tasks_thread_pool, heavy_input)
    _, process_pool_time = measure_execution_time(run_heavy_tasks_process_pool, heavy_input)

    print(f"Sequential time:   {sequential_time:.4f} seconds")
    print(f"ThreadPool time:   {thread_pool_time:.4f} seconds")
    print(f"ProcessPool time:  {process_pool_time:.4f} seconds")
    print("Usually ProcessPool is faster for CPU-bound tasks because it bypasses GIL.")

    # Task 8
    print_task_header(8, "Parallel pipeline: map -> filter -> reduce")
    pipeline_data = range(100)
    squared_values = parallel_map(square, pipeline_data)
    filtered_values = list(filter(lambda x: x > 100, squared_values))
    reduced_sum = reduce(lambda acc, value: acc + value, filtered_values, 0)
    print("Result of parallel pipeline:", reduced_sum)

    # Task 9
    print_task_header(9, "Functional pipeline API")
    pipeline_steps = [
        lambda items: parallel_map(square, items),
        lambda items: list(filter(lambda x: x > 100, items)),
        lambda items: reduce(lambda acc, value: acc + value, items, 0),
    ]
    pipeline_result = pipeline(range(100), pipeline_steps)
    print("Pipeline API result:", pipeline_result)

    # Task 10
    print_task_header(10, "Safe parallel map")
    risky_input = [5, 2, 1, 0, -2]
    safe_results = safe_parallel_map(risky, risky_input)
    print("Input:", risky_input)
    for value, (is_success, result) in zip(risky_input, safe_results):
        if is_success:
            print(f"risky({value}) -> {result}")
        else:
            print(f"risky({value}) failed -> {result}")
    print("Program continues because errors are handled per item.")

    # Task 11
    print_task_header(11, "Parallel transaction processing")
    transactions = range(1_000_000)
    valid_transactions = list(filter(is_valid_transaction, transactions))
    processed_transactions = parallel_map(apply_transaction_fee, valid_transactions)
    total_transactions_sum = sum(processed_transactions)
    print("Valid transactions count:", len(valid_transactions))
    print("Total sum after fee:", total_transactions_sum)

    # Task 12
    print_task_header(12, "API simulation: sequential vs parallel")
    api_items = list(range(10))

    _, sequential_fetch_time = measure_execution_time(fetch_sequential, api_items)
    _, parallel_fetch_time = measure_execution_time(fetch_parallel, api_items)

    print(f"Sequential fetch time: {sequential_fetch_time:.4f} seconds")
    print(f"Parallel fetch time:   {parallel_fetch_time:.4f} seconds")
    print("Parallel version is faster for I/O-bound tasks like waiting on API calls.")


if __name__ == "__main__":
    main()

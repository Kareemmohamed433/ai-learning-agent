# observability.py
import time
import functools
from typing import Any, Callable

class UnifiedTracker:
    """
    Advanced unified class that works as both a Decorator and Context Manager simultaneously,
    supports customization as a Dictionary, and absorbs any additional parameters to prevent errors.
    """
    def __init__(self, component_name: str, *args: Any, **kwargs: Any):
        self.component_name = component_name
        self.args = args
        self.kwargs = kwargs
        self.start_time = None
        self.data = {}  # Internal storage for data to be assigned as dictionary

    # Fix for "does not support item assignment" issue
    def __setitem__(self, key: Any, value: Any):
        self.data[key] = value

    def __getitem__(self, key: Any) -> Any:
        return self.data.get(key, None)

    # --- Run as Context Manager (via 'with' statement) ---
    def __enter__(self):
        self.start_time = time.time()
        print(f"📊 [Metrics Context] [START] {self.component_name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time if self.start_time else 0
        if exc_type:
            print(f"🛑 [Metrics Context] [ERROR] Failed in {self.component_name} after {duration:.2f} seconds | Reason: {exc_val}")
        else:
            print(f"📈 [Metrics Context] [SUCCESS] {self.component_name} | Duration: {duration:.2f} seconds")
        return False  # To not hide exceptions if they occur unexpectedly

    # --- Run as Decorator (via @ symbol) ---
    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*func_args: Any, **func_kwargs: Any) -> Any:
            start_time = time.time()
            print(f"🔮 [Metrics Decorator] [START] {self.component_name} -> {func.__name__}")
            try:
                result = func(*func_args, **func_kwargs)
                duration = time.time() - start_time
                tokens_est = len(str(result)) // 4 if result else 0
                print(f"✅ [Metrics Decorator] [SUCCESS] {self.component_name} | Time: {duration:.2f} sec | Estimated Tokens: {tokens_est}")
                return result
            except Exception as e:
                duration = time.time() - start_time
                print(f"❌ [Metrics Decorator] [FAILURE] {self.component_name} failed after {duration:.2f} seconds | Error: {str(e)}")
                raise e
        return wrapper

# ─── Name bindings to absorb old calls with support for *args and **kwargs ───
# Adding *args and **kwargs here is the key to solving the 'unexpected keyword argument' error
def log_llm_call(component_name: str, *args: Any, **kwargs: Any):
    return UnifiedTracker(component_name, *args, **kwargs)

def track_llm_call(component_name: str, *args: Any, **kwargs: Any):
    return UnifiedTracker(component_name, *args, **kwargs)
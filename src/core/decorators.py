"""Wiederverwenbare Dekoratoren."""
import functools
import time
from typing import Callable, Optional

from src.core.metrics import StepMetrics

def timing(_func: Optional[Callable] = None, *, metrics: Optional[StepMetrics] = None) -> Callable:
    """Dekorator, der die Ausführungszeit einer Funktion misst und optional in StepMetrics aufzeichnet.

    Args:
        _func (Optional[Callable]): Die zu dekorierende Funktion. Wird automatisch gesetzt, wenn der Dekorator ohne Argumente verwendet wird.
        metrics (Optional[StepMetrics]): Ein StepMetrics-Objekt, in dem die Metriken aufgezeichnet werden sollen.

    Returns:
        Callable: Die dekorierte Funktion.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                end_time = time.perf_counter()
                duration = end_time - start_time

                if metrics is not None:
                    metrics.add(name=func.__name__, duration=duration)

        return wrapper

    if _func is not None:
        return decorator(_func)
    else:
        return decorator
"""Orchestrierung der Pipeline-Schritte."""
from typing import Iterable
import time
import pandas as pd

from src.core.pipeline_step import PipelineStep
from src.core.metrics import StepMetrics
from src.core.logger import get_logger

logger = get_logger(__name__)

class Pipeline:
    """
    Führt eine Reihe von Pipeline-Schritten aus, die auf einen DataFrame angewendet werden.
    Jeder Schritt ist eine Instanz von PipelineStep, die die run-Methode implementiert.
    """

    def __init__(self, steps: Iterable[PipelineStep], metrics: StepMetrics | None = None):
        self._steps = list(steps)
        self._metrics = metrics 

    @property
    def steps(self) -> list[PipelineStep]:
        """Gibt die Liste der Pipeline-Schritte zurück."""
        return list(self._steps)

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        current = data

        for step in self._steps:
            # logger.info(f"Running step: {step.__class__.__name__}")
            logger.info("Running step: %s", type(step).__name__)
            start_time = time.perf_counter()
            try:
                current = step.run(current)
            finally:
                if self._metrics is not None:
                    self._metrics.add(
                        name=type(step).__name__,
                        duration=time.perf_counter() - start_time,
                    )
        return current
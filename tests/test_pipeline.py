import unittest
import pandas as pd
from src.core.pipeline import Pipeline
from src.core.pipeline_step import PipelineStep
from src.core.metrics import StepMetrics

class AppendColumnStep(PipelineStep):
    def __init__(self, column: str):
        self.column = column

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        data = data.copy()
        data[self.column] = True
        return data

class FailStep(PipelineStep):
    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        raise ValueError("Intentional failure for testing.")

class TestPipeline(unittest.TestCase):

    def test_empty_pipeline_returns_input(self):
        pipeline = Pipeline(steps=[])
        input_data = pd.DataFrame({"value": [1, 2, 3]})
        output_data = pipeline.run(input_data)
        pd.testing.assert_frame_equal(input_data, output_data)

    def test_pipeline_runs_steps_in_order(self):
        steps = [AppendColumnStep("step1"), AppendColumnStep("step2")]
        pipeline = Pipeline(steps=steps)
        input_data = pd.DataFrame({"value": [1, 2, 3]})
        output_data = pipeline.run(input_data)
        self.assertIn("step1", output_data.columns)
        self.assertIn("step2", output_data.columns)

    def test_pipeline_metrics_recorded(self):
        steps = [AppendColumnStep("step1"), AppendColumnStep("step2")]
        metrics = StepMetrics()
        pipeline = Pipeline(steps=steps, metrics=metrics)
        input_data = pd.DataFrame({"value": [1, 2, 3]})
        pipeline.run(input_data)
        self.assertEqual(len(metrics.records), 2)
        self.assertEqual(metrics.records[0].name, "AppendColumnStep")
        self.assertEqual(metrics.records[1].name, "AppendColumnStep")

    def test_exception_propagates(self):
        steps = [AppendColumnStep("step1"), FailStep(), AppendColumnStep("step2")]
        pipeline = Pipeline(steps=steps)
        input_data = pd.DataFrame({"value": [1, 2, 3]})
        with self.assertRaises(ValueError):
            pipeline.run(input_data)
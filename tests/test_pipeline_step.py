import unittest
import pandas as pd
from src.core.pipeline_step import PipelineStep

class DummyStep(PipelineStep):
    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        # Dummy processing logic
        data = data.copy()
        data["touched"] = True
        return data

class TestPipelineStep(unittest.TestCase):

    def test_cannot_instantiate_abstract_class(self):
        with self.assertRaises(TypeError):
            PipelineStep() # type: ignore

    def test_concrete_step_implements_run(self):
        step = DummyStep()
        input_data = pd.DataFrame({"value": [1, 2, 3]})
        output_data = step.run(input_data)
        self.assertIn("touched", output_data.columns)
        self.assertTrue(all(output_data["touched"]))

    def test_run_has_abstract_method(self):
        step = DummyStep()
        self.assertTrue(callable(getattr(step, "run", None)))
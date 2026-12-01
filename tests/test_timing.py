import unittest
from unittest.mock import patch
from src.core.decorators import timing

class TestTimingDecorator(unittest.TestCase):

    def test_returns_original_return_value(self):
        @timing
        def add(a, b):
            return a + b

        result = add(2, 3)
        self.assertEqual(result, 5)

    def test_preserves_function_metadata(self):
        @timing
        def my_function(a, b):
            """Multiplies two numbers."""
            return a * b

        self.assertEqual(my_function.__name__, 'my_function')
        self.assertEqual(my_function.__doc__, 'Multiplies two numbers.')

    def test_records_duration_in_metrics(self):
        from src.core.metrics import StepMetrics

        metrics = StepMetrics()

        @timing(metrics=metrics)
        def slow():
            return "ok"

        slow()

        self.assertEqual(len(metrics.records), 1)
        self.assertEqual(metrics.records[0].name, 'slow')
        self.assertGreaterEqual(metrics.records[0].duration, 0.0)  # Duration should be non-negative

    def test_works_without_metrics(self):
        @timing
        def plain():
            return 42

        result = plain()
        # Darf nicht crashen, wenn keine metrics übergeben wird
        self.assertEqual(result, 42)

    def test_passes_arguments_through(self):
        @timing
        def greet(name, greeting="Hallo"):
            return f"{greeting}, {name}!"

        self.assertEqual(greet("Alice"), "Hallo, Alice!")
        self.assertEqual(greet("Bob", greeting="Hi"), "Hi, Bob!")


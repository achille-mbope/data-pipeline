import logging
import unittest
from src.core.logger import get_logger

class TestLogger(unittest.TestCase):

    def test_returns_logger_instance(self):
        logger = get_logger("test.module")
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, 'test.module') 

    def test_same_name_returns_same_logger(self):
        logger1 = get_logger("test.module")
        logger2 = get_logger("test.module")
        self.assertIs(logger1, logger2)
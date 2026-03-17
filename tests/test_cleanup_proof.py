import unittest
import io
import sqlite3
from pathlib import Path
from tests.demo_suite import TMP_DIRS, CONNS, InnerPass, InnerFail, InnerError, InnerSetupError

class TestCleanupProof(unittest.TestCase):
    def test_resources_are_cleaned_up(self):

        loader = unittest.defaultTestLoader
        suite = unittest.TestSuite([
            loader.loadTestsFromTestCase(InnerPass),
            loader.loadTestsFromTestCase(InnerFail),
            loader.loadTestsFromTestCase(InnerError),
            loader.loadTestsFromTestCase(InnerSetupError),
        ])

        runner = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0)
        result = runner.run(suite)

        self.assertGreaterEqual(len(result.failures), 1, "Должен быть минимум 1 Fail")
        self.assertGreaterEqual(len(result.errors), 1, "Должен быть минимум 1 Error")

        self.assertTrue(len(TMP_DIRS) > 0, "Список директорий не должен быть пустым")
        for path_str in TMP_DIRS:
            with self.subTest(path=path_str):
                self.assertFalse(Path(path_str).exists(), f"Директория {path_str} не удалена")

        self.assertTrue(len(CONNS) > 0, "Список соединений не должен быть пустым")
        for conn in CONNS:
            with self.subTest(conn=conn):
                with self.assertRaises(sqlite3.ProgrammingError):
                    conn.execute("SELECT 1")

if __name__ == "__main__":
    unittest.main()

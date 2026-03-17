import unittest
import tempfile
import sqlite3

# Глобальные коллекции для отслеживания ресурсов
TMP_DIRS = []
CONNS = []

class _BaseWithResources(unittest.TestCase):
    def setUp(self):
        # Создаем временную директорию
        tmp = tempfile.TemporaryDirectory()
        TMP_DIRS.append(tmp.name)
        self.addCleanup(tmp.cleanup)

        # Создаем соединение с БД
        conn = sqlite3.connect(":memory:")
        CONNS.append(conn)
        self.addCleanup(conn.close)

        # Использование ресурса
        conn.execute("CREATE TABLE test (id INTEGER PRIMARY KEY)")
        conn.execute("INSERT INTO test DEFAULT VALUES")
        conn.commit()

class InnerPass(_BaseWithResources):
    def test_success(self):
        self.assertTrue(True)

class InnerFail(_BaseWithResources):
    def test_failure(self):
        self.assertEqual(1, 2)

class InnerError(_BaseWithResources):
    def test_error(self):
        raise RuntimeError("Ошибка в тесте")

class InnerSetupError(unittest.TestCase):
    def setUp(self):
        # Ресурсы должны освободиться даже если setUp упадет после их создания
        tmp = tempfile.TemporaryDirectory()
        TMP_DIRS.append(tmp.name)
        self.addCleanup(tmp.cleanup)

        conn = sqlite3.connect(":memory:")
        CONNS.append(conn)
        self.addCleanup(conn.close)

        raise RuntimeError("Ошибка в setUp")

    def test_skipped_due_to_setup_error(self):
        pass

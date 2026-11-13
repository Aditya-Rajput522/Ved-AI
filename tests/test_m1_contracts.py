import unittest

from ved_ai.domain.task import TaskResult, TaskStatus


class TaskContractTests(unittest.TestCase):
    def test_task_status_contract(self):
        result = TaskResult(TaskStatus.COMPLETED, "ok")
        self.assertEqual(result.status.value, "Completed")
        self.assertEqual(result.message, "ok")


if __name__ == "__main__":
    unittest.main()

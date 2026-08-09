import unittest

from demo_controller import choose_action, merge_latest_pending


class DemoControllerTests(unittest.TestCase):
    def test_latest_sample_replaces_pending_sample_from_same_node(self):
        pending = [
            {"node_id": "A", "sample_time": 1},
            {"node_id": "B", "sample_time": 1},
        ]
        merged = merge_latest_pending(pending, {"node_id": "A", "sample_time": 2})
        self.assertEqual(
            merged,
            [
                {"node_id": "A", "sample_time": 2},
                {"node_id": "B", "sample_time": 1},
            ],
        )

    def test_invalid_or_offline_sample_closes_before_nominal_policy(self):
        self.assertEqual(choose_action({"valid": False, "online": True}), "close")
        self.assertEqual(choose_action({"valid": True, "online": False}), "close")
        self.assertEqual(choose_action({"valid": True, "online": True}), "nominal")


if __name__ == "__main__":
    unittest.main()

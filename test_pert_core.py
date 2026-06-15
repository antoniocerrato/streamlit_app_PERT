import unittest

from pert_core import calculate_cpm, generate_random_project, topological_layers, transitive_reduction


class PertCoreTests(unittest.TestCase):
    def test_known_network(self):
        activities = ["A", "B", "C", "D", "E", "F", "G", "H"]
        durations = {"A": 4, "B": 3, "C": 5, "D": 2, "E": 6, "F": 4, "G": 3, "H": 2}
        predecessors = {
            "A": set(),
            "B": {"A"},
            "C": {"A"},
            "D": {"B", "C"},
            "E": {"B"},
            "F": {"D", "E"},
            "G": {"C"},
            "H": {"F", "G"},
        }
        _, metadata = calculate_cpm(activities, durations, predecessors)
        self.assertEqual(metadata["project_duration"], 19)
        self.assertEqual(metadata["critical_paths"], [["A", "B", "E", "F", "H"]])

    def test_cycle_detection(self):
        _, remaining = topological_layers(
            ["A", "B"], {"A": {"B"}, "B": {"A"}}
        )
        self.assertEqual(remaining, ["A", "B"])

    def test_transitive_reduction(self):
        reduced = transitive_reduction(
            ["A", "B", "C"],
            {"A": set(), "B": {"A"}, "C": {"A", "B"}},
        )
        self.assertEqual(reduced, {"A": set(), "B": {"A"}, "C": {"B"}})

    def test_random_projects_are_acyclic(self):
        for seed in range(20):
            df = generate_random_project(12, 1, 10, 0.3, seed, True, True)
            activities = df["Activity"].tolist()
            predecessors = {
                row.Activity: ({p.strip() for p in row.Predecessors.split(",") if p.strip()})
                for row in df.itertuples()
            }
            _, remaining = topological_layers(activities, predecessors)
            self.assertFalse(remaining)


if __name__ == "__main__":
    unittest.main()

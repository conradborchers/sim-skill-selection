"""Helper class to manage problem pool."""
import os
import json
from collections import defaultdict


class SingleStepPool():
    """Manages problem pool for simulation."""

    def __init__(self, problem_path: str) -> None:
        """Create new ProblemPool object.

        Args:
            problem_path (str): path to problem file
        """
        assert os.path.exists(problem_path), "path needs to point to valid file"
        with open(problem_path, "r") as file:
            solution_paths = json.load(file)

        counter = 0
        self.problems = {}
        for k in solution_paths:
            path = solution_paths[k]
            for i in range(len(path)):
                self.problems[counter] = path[i:(i + 1)]
                counter += 1
        self.problem_path = problem_path
        self.problem_shown = {p: False for p in self.problems}

    def get_available_problems(self):
        """Return list of p_ids that have not been shown yet.

        Returns:
            p_ids (str): list of available problem IDs
        """
        p_ids = [p for p in self.problems if not self.problem_shown[p]]
        return p_ids

    def mark_problem(self, p_id):
        """Mark selected problem as shown.

        Args:
            p_id (str): problem ID to mark as selected
        """
        assert p_id in self.problems, "received unknown problem ID"
        self.problem_shown[p_id] = True

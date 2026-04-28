"""Helper class to log and analyse simulation data."""
import numpy as np


class SimLogger():
    """Helper class to log and analyse simulation data."""

    def __init__(self):
        """Create new SimLogger object."""
        self.num_logs = 0
        self.buffer = []
        self.logs = []

    def save_buffer(self):
        """Save buffer to permanent logs and reset for next run."""
        self.logs.append(self.buffer)
        self.num_logs += 1
        self.buffer = []

    def to_buffer(self, p_log):
        """Add problem-level log to buffer.

        Args:
            p_log (dict): step-level question, correctness, mastery information
        """
        self.buffer.append(p_log)

    def get_masteries(self):
        """Compute avg. mastery after each problem across all logs.

        Returns:
            masteries (dict): average mastery for each KC over time
        """
        assert len(self.logs) >= 1, "need add least one stored log"
        assert np.all([len(lo) == len(self.logs[0]) for lo in self.logs]), \
            "All logs are expected to be of same length"
        masteries = {k: [] for k in self.logs[0][0]["masteries"][0]}
        for i in range(len(self.logs[0])):  # iterate after each problem
            for kc in masteries:
                avg = np.mean([lo[i]["masteries"][-1][kc] for lo in self.logs])
                masteries[kc].append(avg)
        return masteries

    def get_opportunities(self):
        """Compute avg. opportunity number after each problem across all logs.

        Returns:
            opportunities (dict): average opportunity number for each KC
        """
        assert len(self.logs) >= 1, "need add least one stored log"
        assert np.all([len(lo) == len(self.logs[0]) for lo in self.logs]), \
            "All logs are expected to be of same length"
        opportunities = {k: [] for k in self.logs[0][0]["masteries"][0]}
        for i in range(len(self.logs[0])):  # iterate after each problem
            for kc in opportunities:
                counts = []
                for lo in self.logs:  # go through all logs
                    c = 0
                    for j in range(i + 1):  # move to current problem
                        for step in lo[j]["steps"]:
                            c += np.sum([k == kc for k in step])
                    counts.append(c)
                opportunities[kc].append(np.mean(counts))
        return opportunities

    def get_opportunities_sum(self):
        """Compute avg. opportunity number after each problem across all logs.

        Returns:
            opportunities (dict): average opportunity number for each KC
        """
        assert len(self.logs) >= 1, "need add least one stored log"
        assert np.all([len(lo) == len(self.logs[0]) for lo in self.logs]), \
            "All logs are expected to be of same length"
        opportunities = {k: [] for k in self.logs[0][0]["masteries"][0]}
        for i in range(len(self.logs[0])):  # iterate after each problem
            for kc in opportunities:
                counts = []
                for lo in self.logs:  # go through all logs
                    c = 0
                    for j in range(i + 1):  # move to current problem
                        for step in lo[j]["steps"]:
                            c += np.sum([k == kc for k in step])
                    counts.append(c)
                opportunities[kc].append(np.mean(counts))
        return opportunities

    def get_kc_opportunity(self, n_probs=-1):
        """Get KC opportunity information for downstream analysis.

        Returns:
            log_dfs (list): Contains information for each individual run
            n_probs (int): number of problems to consider (-1 for all)
        """
        assert len(self.logs) >= 1, "need add least one stored log"
        assert np.all([len(lo) == len(self.logs[0]) for lo in self.logs]), \
            "All logs are expected to be of same length"
        assert n_probs <= len(self.logs[0]), "Not: n_probs < len(self.logs[0])"
        if n_probs == -1:  # -1 to consider all problems
            n_probs = len(self.logs[0])
        log_dfs = []
        for log in self.logs:
            dfs = {}
            for k in log[0]["masteries"][-1]:
                dfs[k] = {"att_number": [0], "correct": [-1],
                          "mastery": [log[0]["masteries"][-1][k]]}
            for e in log[:n_probs]:
                for i, step in enumerate(e["steps"]):
                    for j, k in enumerate(step):
                        dfs[k]["att_number"].append(len(dfs[k]["correct"]))
                        dfs[k]["correct"].append(e["corrects"][i][j])
                        dfs[k]["mastery"].append(e["masteries"][i][k])
            log_dfs.append(dfs)
        return log_dfs

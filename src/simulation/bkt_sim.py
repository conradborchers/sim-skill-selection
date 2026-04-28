"""Student simulation implemented using BKT."""
import numpy as np
import pandas as pd

PARAM = ["Skill name", "P-Known", "P-Learn", "P-Guess", "P-Slip"]


class BKTSim():
    """Implements student simulation using BKT."""

    def __init__(self, data_path: str, seed=0, verbose=False) -> None:
        """Initialize new BKT simulator object

        Args:
            data_path (str): path to model parameters
            seed (int): random seed
            verbose (bool): show model fit statistics
        """
        self.seed = seed
        self.data_path = data_path
        param_df = pd.read_csv(data_path)
        self.params = {} 
        for kc, p_known, p_learn, p_guess, p_slip in param_df[PARAM].values:
            self.params[kc] = {
                "p_known": p_known,
                "p_learn": p_learn,
                "p_guess": p_guess,
                "p_slip": p_slip
            }
        self.masteries = {kc: np.random.binomial(1, self.params[kc]["p_known"])
                          for kc in self.params}

    def reset_state(self):
        """Reset and initialize state before starting simulation."""
        self.masteries = {kc: np.random.binomial(1, self.params[kc]["p_known"])
                          for kc in self.params}

    def get_state(self):
        """Get student knowledge state.

        Returns:
            masteries (dict): contains mastery of each individual KC
        """
        return self.masteries

    def simulate_response(self, kcs):
        """Simulate student response to particular problem.

        Following LearnSphere we use average BKT probability for prediction.

        Args:
            kcs (list): kcs relevant for current problem/step

        Returns:
            p_cor (float): probability of correct response
            cor (int): sampled response correctness
        """
        probs = []
        for k in kcs:
            if self.masteries[k]:
                probs.append(1 - self.params[k]["p_slip"])
            else:
                probs.append(self.params[k]["p_guess"])
        p_cor = np.prod(probs)
        # p_cor = np.mean(probs)
        cor = np.random.binomial(1, p_cor)
        return p_cor, cor

    def update_state(self, kcs, cors):
        """Update student knowledge state.

        Args:
            kcs (list): name of attempted kcs
            cors (list): correctness for each kc
        """
        for k in kcs:
            if not self.masteries[k]:
                transition = np.random.binomial(1, self.params[k]["p_learn"])
                self.masteries[k] = transition

"""Implements student practice evaluation with 4-parameter BKT model"""
import pandas as pd
from collections import defaultdict
from src.simulation.util import read_file, prepare_kc_mapping, init_BKT_models

BASE_MODEL = "./artifacts/base_bkt.pkl"
DATA_COLUMNS = ['KC (Default)', 'success']
BKT_PARAMS = ["Skill name", "P-Known", "P-Learn", "P-Guess", "P-Slip"]
MASTERY_THRESHOLD = 0.95
DUMMY_KC = "DUMMY"

# NOTE: DEPRECATED CODE


class BKTEval():
    """Implements evaluation of student data with BKT."""

    def __init__(self, data_path: str, param_path: str, seed=0) -> None:
        """Initialize new AFM simulator object

        Args:
            data_path (str): path to datashop dataset
            param_path (str): path to BKT parameters
        """
        self.data_path = data_path
        self.param_path = param_path
        self.df = read_file(data_path)
        self.seed = seed
        self.kc_map = prepare_kc_mapping(self.df)
        self.bkts = init_BKT_models(self.param_path, seed=seed)

    def prepare_student_data(self):
        """Prepare student data for evaluation.

        Returns:
            student_data (dict): with data for evaluation
        """
        student_data = {}
        for s_id in self.df["Anon Student Id"].unique():
            s_df = self.df[self.df["Anon Student Id"] == s_id]
            student_data[s_id] = {k: {"att_number": [], "correct": []}
                                  for k in self.kc_map}
            # preprocess student attempts
            for kcs, correct in s_df[DATA_COLUMNS].values:
                for kc in kcs.split("~~"):
                    n = len(student_data[s_id][kc]["att_number"])
                    student_data[s_id][kc]["att_number"].append(n)
                    student_data[s_id][kc]["correct"].append(correct)
            # NOTE: add additional column to compute final knowledge state
            for kc in self.kc_map:
                n = len(student_data[s_id][kc]["att_number"])
                student_data[s_id][kc]["att_number"].append(n)
                student_data[s_id][kc]["correct"].append(1)
        return student_data

    def prepare_bkt_df(self, kc_data):
        """Prepare dataframe for BKT predictions.

        Args:
            kc_data (dict): student data on individual KC

        Returns:
            kc_df (pd.DataFrame): KC data reformated as DataFrame
        """
        kc_df = pd.DataFrame()
        kc_df["Anon Student Id"] = [0] * (kc_data["att_number"][-1] + 1)
        kc_df["Row"] = kc_data["att_number"]
        kc_df["KC(Default)"] = [DUMMY_KC] * (kc_data["att_number"][-1] + 1)
        kc_df["Correct First Attempt"] = kc_data["correct"]
        return kc_df

    def compile_evaluation(self):
        """Compile evaluations of student learning process.

        Returns:
            student_data (dict): student data together with mastery estimates
            ou_practice (dict): quantifies over and under practice
        """
        s_data = self.prepare_student_data()
        ou_practice = defaultdict(dict)
        for s_id in s_data:
            for kc in s_data[s_id]:
                kc_df = self.prepare_bkt_df(s_data[s_id][kc])
                # estimate mastery
                s_data[s_id][kc] = self.bkts[kc].predict(data=kc_df)

                # determine overpractice
                total_attempts = s_data[s_id][kc]["Row"].values[-1]
                for idx in range(1, total_attempts + 1):
                    master = s_data[s_id][kc]["state_predictions"].values[-idx]
                    if master < MASTERY_THRESHOLD:  # most recent below
                        break
                overpractice = max(0, (idx - 2))
                underpractice = 0
                if idx == 1:  # detected underpractice
                    master = s_data[s_id][kc]["state_predictions"].values[-1]
                    p_learn = self.bkts[kc].fit_model[DUMMY_KC]["learns"]
                    assert p_learn > 0, "assert p_learn > 0"
                    while master < MASTERY_THRESHOLD:  # steps till mastery
                        master = master + ((1 - master) * p_learn)
                        underpractice += 1
                ou_practice[s_id][kc] = {
                    "total_attempts": total_attempts,
                    "overpractice": overpractice,
                    "additional_needed": underpractice
                }
        return s_data, ou_practice

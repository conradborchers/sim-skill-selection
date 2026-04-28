# configuration
import os
import random
import numpy as np
import pandas as pd
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from src.simulation.bkt_inference import BKTInference
from src.simulation.problem_pool import ProblemPool

class XAI_Estimates():
    def __init__(self, problem_pool:ProblemPool, bkt_inf:BKTInference,  all_skills:list):
        self.problem_pool = problem_pool
        self.all_skills = all_skills
        self.bkt_inf = bkt_inf
        # print("all skills ", self.all_skills)

    def get_avg_opportunities(self) -> dict:

        # get all available problems
        problems = self.problem_pool.problems
        available_problems = self.problem_pool.get_available_problems()
        
        total_opportunities = {skill:[] for skill in self.all_skills}

        # for each problem, identify the number of opportunities for a skill
        for p_id in available_problems:

            cur_opportunities = {skill:0 for skill in self.all_skills}

            for step in problems[p_id]:
                for skill in step:
                    if skill in self.all_skills:
                        cur_opportunities[skill] +=1
            
            # print("all skills ", self.all_skills)
            # print("current opportunities ", cur_opportunities)

            for skill in self.all_skills:
                if cur_opportunities[skill] > 0:
                    total_opportunities[skill].append(cur_opportunities[skill])
        
        # compute avg opportunities
        for skill in self.all_skills:
            if len(total_opportunities[skill]) == 0:
                total_opportunities[skill] = [0]

        average_opportunites = {skill: (sum(opps)/len(opps)) for skill, opps in total_opportunities.items()} 
        # print(total_opportunities)

        return average_opportunites

    def get_estimates(self, bkts: dict) -> dict: 
        """ case can be "best" or "worst" """

        avg_opps = self.get_avg_opportunities()

        def get_estimates_for_case(case):
            case_estimates = {skill: 0 for skill in self.all_skills}

            for skill in self.all_skills:
                opps = round(avg_opps[skill])

                if case == "best":
                    cors = [1] * opps

                else: # case == "worst":
                    cors = [0] * opps

                # else: # case == "usual"
                #     cors = []
                #     for i in range(opps):
                #         p = bkts[skill]
                #         rand = 1 if random.random() < p else 0

                #         cors.append(rand)

                case_estimates[skill] = self.bkt_inf.manual_final_bkt(skill, cors, bkts)
            
            return case_estimates
        
        estimates = {case: get_estimates_for_case(case) for case in ["best", "worst"]}

        usual_case = {skill: 0 for skill in self.all_skills}

        for skill in self.all_skills:
            usual_case[skill] = estimates["worst"][skill] + bkts[skill] * (estimates["best"][skill] - estimates["worst"][skill])
        
        estimates["usual"] = usual_case

        estimates["current"] = bkts

        reformatted_estimates = {skill:{"p_known": bkts[skill], "best_case":estimates["best"][skill], "worst_case":estimates["worst"][skill], "usual_case":estimates["usual"][skill]} for skill in self.all_skills}
        
        return reformatted_estimates
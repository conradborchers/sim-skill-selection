# configuration
import os
import numpy as np
import pandas as pd
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from src.simulation.afm_sim import AFMSim
from src.simulation.bkt_sim import BKTSim
from src.simulation.bkt_inference import BKTInference
from src.simulation.sim_step_logger import SimStepLogger
from src.simulation.random_scheduler import RandomScheduler
from src.simulation.util import set_random_seeds

from src.simulation.util import set_random_seeds

MASTER_THRESH = 0.95
LIMITER_TYPER = "NONE" #"OPPORTUNITY"  # "NONE", "PROBLEMS", "STEPS", "OPPORTUNITY"
LIMITER_N = 100000 # 22 was median problem for problem limiter
SEED = 0
set_random_seeds(SEED)

from src.simulation.bkt_inference import BKTInference
SEED = 0

import numpy as np

from src.simulation.sample_strategy import SampleSelectionStrategyScheduler

def init_p_log(inference):
    """Prepare p_log to reflect initial student mastery.
    
    Args:
        inference: knowledge inference object (e.g., BKTInference)

    Returns:
        p_log (dict): log for problem practice
    """
    p_log = {
        "p_id": "INIT",
        "step": [],
        "corrects": [],
        "masteries": inference.get_state()
    }
    return p_log

def simulate_step(simulator, inference, p_id, step):
    """Simulate student practicing one problem.
    
    Args:
        simulator: student simulator object (e.g., AFMSim)
        inference: knowledge inference object (e.g., BKTInference)
        p_id (str): identifier for current practice problem
        step (list): list with KCs for one step
    
    Returns:
        p_log (dict): log for step practice
    """
    _, cor = simulator.simulate_response(step)
    cors = [cor for _ in step]
    simulator.update_state(step, cors)
    inference.update_state(step, cors)
    masteries = inference.get_state()
    p_log = {"p_id": p_id, "step": step, "corrects": cors,
             "masteries": masteries}
    return p_log, masteries

def init_scheduler(name, problem_path):
    """Initializes new scheduler object.mro
    
    Args:
        name (str): specifies type of scheduler
        problem_path (str): specifies problem pool for scheduler
    """
    if name == "random":
        return RandomScheduler(problem_path=problem_path)
    elif name == "deterministic":
        return DeterministicScheduler(problem_path=problem_path)
    elif name == "mastery_easy":
        return MasteryEasyScheduler(problem_path=problem_path)
    elif name == "mastery_hard":
        return MasteryHardScheduler(problem_path=problem_path)
    elif name == "focus_det":
        return FocusDetScheduler(problem_path=problem_path)
    elif name == "focus_rnd":
        return FocusRndScheduler(problem_path=problem_path)
    elif name == "focus_practice_cb":
        return FocusedPracticeScheduler(problem_path=problem_path)
    elif name == 'SAMPLE':
        return SampleSelectionStrategyScheduler(problem_path=problem_path)
    else:
        raise ValueError("Unknown scheduler:" + name)

def get_overpract(kc, cors, bkt_paras):
    """Compute number of overpractice opportunities."""
    bkt_inf = BKTInference(para_path=bkt_paras, seed=SEED)
    preds = bkt_inf.manual_bkt(kc, cors)

    # determine overpractice
    for idx in range(1, len(preds) + 1):
        mastery = preds[-idx]
        if mastery < MASTER_THRESH:  # most recent below
            break
    over = max(0, (idx - 2))
    return over


def get_underpract(kc, cors, bkt_paras):
    """Compute number of underpractice opportunities."""
    bkt_inf = BKTInference(para_path=bkt_paras, seed=SEED)
    preds = bkt_inf.manual_bkt(kc, cors)
    #print(preds)
    
    # determine overpractice
    for idx in range(1, len(preds) + 1):
        mastery = preds[-idx]
        if mastery < MASTER_THRESH:  # most recent below
            break

    # determine underpractice
    under = 0
    if idx == 1:  # detected underpractice
        #print('HELLLLLO')
        mastery = preds[-idx]
        p_learn = bkt_inf.paras[kc]["p_learn"]
        while mastery < MASTER_THRESH:  # expected steps till mastery
            mastery = mastery + ((1 - mastery) * p_learn)
            under += 1
    return under


def get_over_underpractice(logger, bkt_paras):
    """Computer over- and under-practice statistics."""
    oppos = logger.get_kc_opportunity()
    
    #over_dicts, under_dicts = [], []
    over_dicts = []
    for student in oppos:
        over_dicts.append({k: get_overpract(k, entry["correct"], bkt_paras)
                           for k, entry in student.items()})    
        #under_dicts.append({k: get_underpract(k, entry["correct"], bkt_paras)
                            #for k, entry in student.items()})    
    #print("created over dict")

    # combined_over_dict = {key: [] for key in over_dicts[0].keys()}
    #combined_under_dict = {key: [] for key in under_dicts[0].keys()}

    
    vals = []
    for d in over_dicts:
        # for key, value in d.items():
        for value in d.values():
            # combined_over_dict[key].append(value)
            vals.append(value)
    # for d in under_dicts:
    #     for key, value in d.items():
    #         combined_under_dict[key].append(value)
    
    # print("combined_over_dict")#, combined_over_dict)
    # print("over_dicts", over_dicts)
    
    # over_mean_dict = \
    #     {key: np.mean(values) for key, values in combined_over_dict.items()}
    # over_std_dict = \
    #     {key: np.std(values) for key, values in combined_over_dict.items()}
    # over_ci_dict = \
    #     {key: f'[{np.quantile(values, 0.025)}, {np.quantile(values, 0.975)}]' for key, values in combined_over_dict.items()}
    # under_ci_dict = \
    #     {key: f'[{np.quantile(values, 0.025)}, {np.quantile(values, 0.975)}]' for key, values in combined_under_dict.items()}
    
    # vals = np.array(list(combined_over_dict.values()))
    #print("have individual dicts")

    total_mean = np.mean(vals)
    total_std = np.std(vals)
    total_ci = f'[{np.quantile(vals, 0.025)}, {np.quantile(vals, 0.975)}]'

    #print("got totals")
    
    # under_mean_dict = \
    #     {key: np.mean(values) for key, values in combined_under_dict.items()}
    # under_std_dict = \
    # #     {key: np.std(values) for key, values in combined_under_dict.items()}
    # sim_count_dict = \
    #     {key: len(values) for key, values in combined_under_dict.items()}

    # return over_mean_dict, over_std_dict, under_mean_dict, under_std_dict, sim_count_dict, over_ci_dict, under_ci_dict, total_mean, total_std, total_ci
    return total_mean, total_std, total_ci


def simulate_student(problem_path, afm_sim, bkt_inf, logger,
                     cut_early=False, limit_type="NONE", limit_n=1000, replenish_problems_when_empty=True, sched=SampleSelectionStrategyScheduler, prev_masteries={}):
    
    assert limit_type in ["NONE", "PROBLEMS", "STEPS", "OPPORTUNITY"]
    scheduler = sched(problem_path=problem_path, bkt_inf=bkt_inf)
    afm_sim.reset_state()
    bkt_inf.reset_state()
    logger.to_buffer(init_p_log(bkt_inf))
    
    # initialize skill and problem history lists
    skill_history = []
    problem_history = []

    # simulation loop
    not_master = ["DUMMY"]
    n_problems, n_steps, n_opps = 0, 0, 0  # for stopping criteria
    break_flag = False
    while True:
        # outer loop
        n_problems += 1
        if (limit_type == "PROBLEMS") and (n_problems > limit_n):
            logger.save_buffer()
            # print("problem limit")
            return
        
        masteries = bkt_inf.get_state()
        # print("masteries ", masteries)
        under_thresh = False
        for prob in masteries.values():
            if prob < MASTER_THRESH:
                under_thresh = True

        if not under_thresh:
            #print('breaking cause under thresh 1')
            break

        # returns problem id, steps for the problem, and the skill for this problem
        p_id, steps, current_skill = scheduler.select_problem(bkt_inf.get_state(), skill_history, problem_history)
        if p_id == -1:  # scheduler returns -1 when problem pool is exhausted
            if not replenish_problems_when_empty:
                #print("no more problems")
                break
            else:
                n_problems -= 1
                scheduler.problem_pool.replenish_pool()
                continue
        
        # adding the skill and problem to the history log
        skill_history.append(current_skill)
        problem_history.append(p_id)

        # initializing dictionary to keep track of opportunities per skill for this problem
        opps_per_skill = {}
        for skill in prev_masteries.keys():
            opps_per_skill[skill] = 0

        # initializing dictionary for xai_estimates
        xai_estimates = {'best': {skill:prob for skill,prob in prev_masteries.items()}, 'worst':{skill:prob for skill,prob in prev_masteries.items()}, 'usual':{skill:prob for skill,prob in prev_masteries.items()}}

        # inner loop
        for i, _ in enumerate(steps):
            if (i > 0) and cut_early:  # NOTE: Cut-early strategy
                knows_all = True
                state = masteries
                for j in range(i, len(steps)):
                    if not np.all([state[k] >= MASTER_THRESH for k in steps[j]]):
                        knows_all = False
                if knows_all:
                    print("breaking cause knowsall")
                    break

            n_steps += 1
            if (limit_type == "STEPS") and (n_steps > limit_n):
                logger.save_buffer()
                print("returning cause too many steps?")
                return
            
            # simulate step and cut
            p_log, masteries = simulate_step(afm_sim, bkt_inf, p_id, steps[i])
            # print("masteries ", masteries)

            

            n_opps += len(steps[i])

            # update opportunities per skill
            for skill in steps[i]:
                opps_per_skill[skill] += 1
                # if skill in opps_per_skill.keys():
                #     opps_per_skill[skill] += 1
                # else:
                #     opps_per_skill[skill] = 1

            # print(f"steps: {steps}")
            # print(f"p_log: {p_log}")
            # print(f"masteries: {masteries}")
            # print(f"n_opps: {n_opps}")

            if (limit_type == "OPPORTUNITY") and (n_opps > limit_n):
                logger.save_buffer()
                print("we're returning cause opps")
                return

            not_master = [k for k in masteries if masteries[k] < 0.95]
            logger.to_buffer(p_log)
    

        for skill in masteries.keys():

            # determines change to masteries in the case where every related step was done correctly
            new_mastery_best = bkt_inf.manual_bkt(skill, [1] * opps_per_skill[skill])[-1]
            xai_estimates["best"][skill] = new_mastery_best


            # determines change to masteries in the case where every related step was done incorrectly
            new_mastery_worst = bkt_inf.manual_bkt(skill, [0] * opps_per_skill[skill])[-1]
            xai_estimates["worst"][skill] = new_mastery_worst
            
        # usual case: take current skill and create random generated array of 1's and 0's: expected probability of 1 is current mastery
        # print(f"opps_per_skill: {opps_per_skill}")
        xai_estimates["usual"] = masteries
        # print(f"xai_estimates: {xai_estimates}")


        # NOTE: Stopping conditions
        ## break if everything is mastered
        #print(len(not_master))
        if len(not_master) == 0:
            # print(masteries)
            # print('breaking cause ALL MASTERED')
            break
        ## break if all unmastered KCs have no content
        available = [scheduler.problem_pool.check_skill_available(kc) for kc in not_master]
        if not np.any(available):
            if not replenish_problems_when_empty:
                print('breaking cause no problems 2')
                break
            else:
                scheduler.problem_pool.replenish_pool()
                #print(masteries)
    # print(skill_history)

    if replenish_problems_when_empty:
        #print(masteries)
        assert np.all([masteries[k] >= MASTER_THRESH for k in masteries]), "not all mastered"
    
    logger.save_buffer()  # save before moving to next student


def run_sim(num_students, scheduler_ref, problem_path, data_path, bkt_paras,
            cut_early=False, SEED=0, limit_type="NONE", limit_n=150, replenish_problems_when_empty=False, sched=SampleSelectionStrategyScheduler, name=""):
    """Run simulation for number of students and return statistics."""
    # initialize models
    #print("####", problem_path)
    afm_sim = AFMSim(data_path=data_path, fit=False, seed=SEED, verb=True)
    bkt_inf = BKTInference(para_path=bkt_paras, seed=SEED)
    # print(bkt_inf.paras)

    # run simulation
    logger = SimStepLogger()
    for _ in tqdm(range(num_students)):
        simulate_student(problem_path, afm_sim, bkt_inf, logger,
                         cut_early=cut_early, limit_type=limit_type, limit_n=limit_n, 
                        replenish_problems_when_empty=replenish_problems_when_empty, sched=sched, prev_masteries=bkt_inf.get_state())
    
    #print("finished simulating")
    # over_d_dat, over_d_dat_std, under_d_dat, under_d_dat_std, sim_count_dict, over_ci_dict, under_ci_dict, total_mean, total_std, total_ci =\
    #     get_over_underpractice(logger, bkt_paras=bkt_paras)
    total_mean, total_std, total_ci =\
        get_over_underpractice(logger, bkt_paras=bkt_paras)
    #print("got over under practice")

    # # TODO: save std and counts -> conduct t-test and add results to paper
    # df_res = pd.melt(pd.DataFrame([over_d_dat]), var_name='kc', value_name='over_practice_diff')
    #print("logger masteries", logger.get_masteries())
    masteries = {k: max(v) for k, v in logger.get_masteries().items()}
    df_res = pd.melt(pd.DataFrame([masteries]), var_name='kc', value_name='final_proficiency')
    # # df_under = pd.melt(pd.DataFrame([under_d_dat]), var_name='kc', value_name='under_practice_diff')

    # df_over_std = pd.melt(pd.DataFrame([over_d_dat_std]), var_name='kc', value_name='over_sd')
    # # df_under_std = pd.melt(pd.DataFrame([under_d_dat_std]), var_name='kc', value_name='under_sd')

    # df_over_ci = pd.melt(pd.DataFrame([over_ci_dict]), var_name='kc', value_name='over_ci')
    # # df_under_ci = pd.melt(pd.DataFrame([under_ci_dict]), var_name='kc', value_name='under_ci')

    # df_res = df_res\
    #     .merge(df_over_std, how='left', on='kc')\
    #     .merge(df_over_ci, how='left', on='kc')

    # df_res['scheduler'] = scheduler_ref
    # df_res['cut_early'] = cut_early
    df_res['n_students'] = num_students
    df_res['afm_params'] = data_path.split('/')[-1].split('.csv')[0].split('_')[-1]
    df_res['bkt_params'] = bkt_paras.split('/')[-1].split('.csv')[0]
    # df_res["under_practice_diff"] = df_under["under_practice_diff"].values
    df_res["replenish"] = replenish_problems_when_empty

    masteries = {k: max(v) for k, v in logger.get_masteries().items()}
    # df_res['final_proficiency'] = df_res.kc.map(masteries)
    masteries = {k: max(v) for k, v in logger.get_opportunities().items()}
    df_res['average_opportunities'] = df_res.kc.map(masteries)

    df_res["total_mean"] = total_mean
    df_res["total_std"] = total_std
    df_res["total_ci"] = total_ci
    df_res["name"] = name

    return df_res, logger

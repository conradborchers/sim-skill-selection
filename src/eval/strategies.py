import random

""" GENERAL STRATEGIES """

def strategy_picker(strategy_functions):
        """
        Returns a contoller function that switches strategy at 50% average mastery.
        strategy_functions: a dictionary of strategt name & function
        """

        strategies = list(strategy_functions.keys())
        start_strategy = random.choice(strategies)

        remaining_strategies = [s for s in strategies if s != start_strategy]
        end_strategy = random.choice(remaining_strategies)

        switched = False

        # average mastery
        def average_mastery(bkt_kc_estimates):
            return sum(bkt_kc_estimates.values()) / len(bkt_kc_estimates)
        
        # select skill
        def select_skill(bkt_kc_estimates, last_practiced_list=None, last_skill=None, current_skill=None, skill_order=None):
            nonlocal switched

            if not switched and average_mastery(bkt_kc_estimates) >= 0.5:
                switched = True
                print(f"Switching strategy from {start_strategy} to {end_strategy}.")
            strategy_name = end_strategy if switched else start_strategy
            strategy_func = strategy_functions[strategy_name]

            # call strategy fucntion with explicit arguments
            if strategy_name == "recency":
                return strategy_func(bkt_kc_estimates, last_practiced_list)
            elif strategy_name == "interleaving":
                return strategy_func(bkt_kc_estimates, last_practiced_list)
            elif strategy_name == "blocking":
                return strategy_func(bkt_kc_estimates, current_skill, skill_order)
            else:
                return strategy_func(bkt_kc_estimates)
            
        return select_skill
        

# Mastery-oriented
def mastery_oriented(bkt_kc_estimates):
    """
    Select the skill with the lowest mastery below threshold.
    If no such skill exists, return -1.
    """

    filtered = {skill:prob for skill, prob in bkt_kc_estimates.items() if prob < 0.95}

    if not filtered:
        return -1
    
    return max(filtered, key=filtered.get)

def interleaving(bkt_kc_estimates, skill_history):
    """
    Select the least recently practiced unmastered skill.
    Avoid the most recently practiced skill.
    """
    unmastered_skills = [skill for skill, prob in bkt_kc_estimates.items() if prob < 0.95]

    if not unmastered_skills:
        return -1

    most_recent = skill_history[-1] if skill_history else None
        
    if len(unmastered_skills) == 1:
        candidates = unmastered_skills
    else:
        candidates = [s for s in unmastered_skills if s != most_recent]

    if not candidates:
        return -1

    # Prioritize least recently used among unmastered candidates
    for skill in skill_history:
        if skill in candidates:
            return skill

    # If none of the history matches, return first unmastered
    return candidates[0]


def blocking(bkt_kc_estimates, skill_history):
    """
    Keep practicing the most recent skill until mastered,
    then move to the next unmastered skill based on original order.
    """
    if not skill_history:
        # No history yet — choose first unmastered skill to start blocking
        for skill in bkt_kc_estimates:
            if bkt_kc_estimates[skill] < 0.95:
                return skill
        return -1  # All skills are already mastered

    current_skill = skill_history[-1]
    if bkt_kc_estimates.get(current_skill, 1.0) < 0.95:
        return current_skill

    # Use a fixed skill order derived from the keys
    for skill in bkt_kc_estimates:
        if bkt_kc_estimates[skill] < 0.95:
            return skill

    return -1


# Weakness targeting
def weakness_targeting(bkt_kc_estimates):
    """
    Select the skill with the lowest mastery below threshold.
    If no such skill exists, return -1.
    """

    filtered = {skill:prob for skill, prob in bkt_kc_estimates.items() if prob < 0.95}

    if not filtered:
        return -1
    
    return min(filtered, key=filtered.get)

# Hardest skills
def strength_targeting(bkt_kc_estimates):
    """
    Select the unmastered skill with highest mastery.
    """
    filtered = {skill:prob for skill, prob in bkt_kc_estimates.items() if prob < 0.95}

    if not filtered:
        return -1
    
    return max(filtered, key=filtered.get)
    

# Review for retention
def review_retention(bkt_kc_estimates):
    """
    Select a skill that is already mastered. Pick random
    if there are multiple. If none, return -1."""

    mastered = [skill for skill, prob in bkt_kc_estimates.items() if prob >= 0.95]

    if not mastered:
        return -1
    
    return random.choice(mastered)

"""
XAI Strategies
"""

"""
Loss Aversion
"""
def loss_aversion(bkt_kc_estimates, ratio):
    """
    Select skills that balance gain vs risk of loss.
    """

""" XAI BASED STRATEGIES """

import random
# XAI Strategies
d_skills = {
"subtraction": {'p_known': 0.71, 'best_case': 0.80, 'usual_case': 0.75, 'worst_case': 0.7},
"addition": {'p_known': 0.21, 'best_case': 0.35, 'usual_case': 0.27, 'worst_case': 0.15},
}

def highest_best_outcome(bkt_kc_xai_estimates):
    """
    0. Highest best-case outcome:
    Select skills that have the highest best case overall. 
    """

    best_skill = None
    best_value = float('-inf')

    for skill, info in bkt_kc_xai_estimates.items():
        value = info['best_case']
        if value > best_value and bkt_kc_xai_estimates[skill]["p_known"] < 0.95:
            best_value = value
            best_skill = skill

    if best_skill == None:
        return -1

    return best_skill

def highest_usual_outcome(bkt_kc_xai_estimates):
    """
    0. Highest best-case outcome:
    Select skills that have the highest best case overall. 
    """

    best_skill = None
    best_value = float('-inf')

    for skill, info in bkt_kc_xai_estimates.items():
        value = info['usual_case']
        if value > best_value and bkt_kc_xai_estimates[skill]["p_known"] < 0.95:
            best_value = value
            best_skill = skill

    if best_skill == None:
        return -1

    return best_skill

def highest_worst_case(bkt_kc_xai_estimates):
    """
    0. Highest best-case outcome:
    Select skills that have the highest best case overall. 
    """

    best_skill = None
    best_value = float('-inf')

    for skill, info in bkt_kc_xai_estimates.items():
        value = info['worst_case']
        if value > best_value and bkt_kc_xai_estimates[skill]["p_known"] < 0.95:
            best_value = value
            best_skill = skill

    if best_skill == None:
        return -1

    return best_skill

def maximize_best_improvement(bkt_kc_xai_estimates):
    """
    1. Maximize best-case outcome:
    Select skills that have the highest best case increase.
    """

    best_skill = None
    best_growth = float('-inf')

    for skill, info in bkt_kc_xai_estimates.items():
        growth = info['best_case'] - info['p_known']
        if growth > best_growth: 
            best_growth = growth
            best_skill = skill
    
    return best_skill

def optimize_usual(bkt_kc_xai_estimates):
    """
    2. Optimize usual case:
    Select skills that show high usual case growth.
    """

    best_skill = None
    best_growth = float('-inf')

    for skill, info in bkt_kc_xai_estimates.items():
        growth = info['usual_case'] - info['p_known']
        if growth > best_growth: 
            best_growth = growth
            best_skill = skill
    
    return best_skill

# def optimize_usual(d_skills):
#     """
#     2. Optimize usual case:
#     Select skills that show high usual case growth.
#     """

#     best_skill = None
#     best_value = float('-inf')

#     for skill, info in d_skills.items():
#         value = info['usual_case']
#         if value > best_value:
#             best_value = value
#             best_skill = skill

#     return best_skill

def minimize_worst_case(bkt_kc_xai_estimates):
    """
    3. Minimize worst case:
    Select skills with smallest worst case loss.
    """
    # best_skill = None
    # best_value = float('-inf')

    # for skill, info in d_skills.items():
    #     value = info['worst_case']
    #     if value > best_value:
    #         best_value = value
    #         best_skill = skill

    # return best_skill
    # best_skill = None
    # best_value = float('-inf')

    # for skill, info in bkt_kc_xai_estimates.items():
    #     value = info['worst_case']
    #     if value < best_value and value < 0.95:
    #         best_value = value
    #         best_skill = skill

    # if best_skill == None:
    #     best_skill = list(bkt_kc_xai_estimates.keys())[-1]
            
    # return best_skill

    # best_skill = None
    # best_value = float('inf')

    # for skill, info in bkt_kc_xai_estimates.items():
    #     value = info['p_known'] - info['worst_case']
    #     if value < best_value:
    #         best_value = value
    #         best_skill = skill

    # if best_skill == None:
    #     best_skill = list(bkt_kc_xai_estimates.keys())[-1]
            
    # return best_skill
    best_skill = None
    best_value = float('inf')

    for skill, info in bkt_kc_xai_estimates.items():
        value = info['p_known'] - info['worst_case']
        if value < best_value and info['p_known'] < 1.0:
            best_value = value
            best_skill = skill

    if best_skill == None:
        best_skill = list(bkt_kc_xai_estimates.keys())[-1]
                
    return best_skill

def highest_mastery(d_skills):
    """
    4. High mastery:
    Select the highest mastery skill.
    """
    best_skill = None
    best_value = float('-inf')

    for skill, info in d_skills.items():
        value = info['p_known']
        if value > best_value:
            best_value = value
            best_skill = skill

    return best_skill

def lowest_mastery(d_skills):
    """
    5. Low mastery:
    Select the lowest matery skill.
    """
    best_skill = None
    best_value = float('-inf')

    for skill, info in d_skills.items():
        value = info['p_known']
        if value < best_value:
            best_value = value
            best_skill = skill

    return best_skill
    
def select_random(bkt_kc_xai_estimates):
    """
    6. Random:
    Select random skill (Disregard XAI)
    """
    skill = random.choice(list(bkt_kc_xai_estimates.keys()))
    while(bkt_kc_xai_estimates[skill]['p_known'] >= 0.95):
        skill = random.choice(list(bkt_kc_xai_estimates.keys()))
    return skill

def select_loss_averse(skills, ratio=2.0):
    """
    7. Loss aversion:
    Select a skill that minimizes risk of loss while balancing gain.
    """
    
    best_score = None
    best_value = float('-inf')

    for skill, info in d_skills.items():
        estimate = info['usual_case']
        worst = info['worst_case']
        penalty = ratio * abs(estimate - worst)
        score = estimate - penalty

        if score > best_score:
            best_score = score
            best_skill = skill

    return best_skill
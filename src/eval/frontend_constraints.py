import random

def closer_to_mastery(bkt_kc_estimates):
    """returns skills closer to (and below) the 0.95 mastery threshold using preferential weighting"""

    # assigning each skill a weight 
    weights = {skill: 1.00/(0.95 - prob) for skill, prob in bkt_kc_estimates.items()}
    
    for skill, prob in weights.items():
        if prob < 0:
            weights[skill] = 0

    # calculating the sum of all skill weights
    total = 0
    for prob in weights.values():
        total += prob

    # selecting skills 
    selected = set()

    for i in range(6):
        rand = float(random.randint(1, int(total * 100)))/100.00
        cur_total = 0

        for skill, prob in weights.items():
            cur_total += prob
            if rand < cur_total:
                selected.add(skill)
                break

    # only returning skills that were selected
    return {skill:prob for skill, prob in bkt_kc_estimates.items() if skill in selected}

def further_from_mastery(bkt_kc_estimates):
    """returns skills further from (and below) the 0.95 mastery threshold using preferential weighting"""

    # assigning each skill a weight 
    weights = {skill: 2.00/(prob) for skill, prob in bkt_kc_estimates.items()}

    for skill, prob in weights.items():
        if prob < 1.05:
            weights[skill] = 0

    # calculating the sum of all skill weights
    total = 0
    for prob in weights.values():
        total += prob

    # selecting skills 
    selected = set()

    for i in range(3):
        rand = float(random.randint(1, int(total * 100)))/100.00
        cur_total = 0

        for skill, prob in weights.items():
            cur_total += prob
            if rand < cur_total:
                selected.add(skill)
                break

    # only returning skills that were selected
    return {skill:prob for skill, prob in bkt_kc_estimates.items() if skill in selected}

def constraint_remove_hardest(bkt_kc_estimates):
        # bkt_kc_estimates --> dict skill: mastery
        hardest_skill = min(bkt_kc_estimates, key=filtered.get)
        return {k: v for k, v in bkt_kc_estimates.items() if k!=hardest_skill}
    


# bkt1 = {"A": 0.3, "B":0.5, "C": 0.93, "D": 0.7, "E": 0.6, "F": 0.82, "G":0.75, "H": 0.45}
# print(further_from_mastery(bkt1))
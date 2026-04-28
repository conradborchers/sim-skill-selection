import random
from collections import Counter
import numpy as np
from itertools import product

from src.simulation.problem_pool import ProblemPool
from src.simulation.bkt_inference import BKTInference
from src.eval.XAI_esimates import XAI_Estimates

try:
    from src.eval.strategies import (
        strength_targeting,
        weakness_targeting,
        interleaving,
        blocking,
        optimize_usual,
        minimize_worst_case,
        highest_usual_outcome,
        select_random,
    )
except Exception:
    strength_targeting = weakness_targeting = interleaving = blocking = None
    optimize_usual = minimize_worst_case = highest_usual_outcome = None
    select_random = None

try:
    from src.eval import frontend_constraints as fcons
except Exception:
    fcons = None

STRATEGY_MAP = {
    "strength_targeting": strength_targeting,
    "weakness_targeting": weakness_targeting,
    "interleaving": interleaving,
    "blocking": blocking,
    "optimize_usual": optimize_usual,
    "minimize_worst_case": minimize_worst_case,
    "highest_usual_outcome": highest_usual_outcome,
    "select_random": select_random,
}

FRONTEND_MAP = {
    "closer_to_mastery": getattr(fcons, "closer_to_mastery", None) if fcons else None,
    "further_from_mastery": getattr(fcons, "further_from_mastery", None) if fcons else None,
    "none": None,
}

ALGO_CONSTRAINTS = ["none", "prefer_easier", "prefer_harder"]


class MySampleSelectionStrategyScheduler:
    def _infer_kc_scope(self):
        occ = self.get_skill_occurrences()
        skills = set()
        for entry in occ.values():
            skills.update(entry.keys())
        return sorted(skills)

    def __init__(
        self,
        problem_path,
        bkt_inf: BKTInference,
        threshold=0.95,
        strategy="select_random",
        frontend_constraint="none",
        algo_constraint="none",
        kc_scope=None,
    ):
        self.problem_path = problem_path
        self.problem_pool = ProblemPool(problem_path)
        self.bkt_inf = bkt_inf
        self.threshold = threshold
        self.strategy_name = strategy
        self.frontend_name = frontend_constraint
        self.algo_constraint = algo_constraint if algo_constraint in ALGO_CONSTRAINTS else "none"
        self.strategy_fn = STRATEGY_MAP.get(strategy, None)
        self.frontend_fn = FRONTEND_MAP.get(frontend_constraint, None)
        self.kc_scope = kc_scope if kc_scope is not None else self._infer_kc_scope()

    def _flatten(self, xss):
        return [x for xs in xss for x in xs]

    def get_skill_occurrences(self):
        return {k: Counter(self._flatten(v)) for k, v in self.problem_pool.problems.items()}

    def get_skill_distribution(self, bkt_kc_estimates):
        skills = {k: v for k, v in bkt_kc_estimates.items() if v < self.threshold}
        total = sum(skills.values())
        if total == 0:
            return {}
        return {k: v / total for k, v in skills.items()}

    def get_focus_scores(self, bkt_kc_estimates, focus_skill):
        problem_skill = self.get_skill_occurrences()
        mastery = bkt_kc_estimates
        unmastered = {s: 1 - p for s, p in mastery.items()}

        def score(entry):
            focus_unm = unmastered.get(focus_skill, 0) * entry.get(focus_skill, 0)
            total_unm = sum(unmastered.get(s, 0) * occ for s, occ in entry.items())
            return (focus_unm / total_unm) if total_unm > 0 else 0

        raw = {pid: score(entry) for pid, entry in problem_skill.items()}
        s = sum(raw.values())
        if s == 0:
            self.problem_pool.add_unavailable_skill(focus_skill)
            return False
        return {k: v / s for k, v in raw.items()}

    def get_difficulty_scores(self, bkt_kc_estimates, focus_skill, easier):
        problem_skill = self.get_skill_occurrences()
        mastery = bkt_kc_estimates
        unmastered = {s: 1 - p for s, p in mastery.items()}

        def diff(entry):
            if entry.get(focus_skill, 0) == 0:
                return 0.0
            score = 0.0
            total = 0.0
            if easier:
                for s, occ in entry.items():
                    score += mastery.get(s, 0) * occ
                    total += occ
            else:
                for s, occ in entry.items():
                    score += unmastered.get(s, 0) * occ
                    total += occ
            return (score / total) if total > 0 else 0.0

        raw = {pid: diff(entry) for pid, entry in problem_skill.items()}
        s = sum(raw.values())
        if s == 0:
            self.problem_pool.add_unavailable_skill(focus_skill)
            return False
        return {k: v / s for k, v in raw.items()}

    def _multinomial_draw(self, d):
        items = sorted(d.items())
        keys = [k for k, _ in items]
        probs = np.array([p for _, p in items], dtype=float)
        probs = probs / probs.sum()
        return np.random.choice(keys, 1, p=probs)[0]

    def select_skill(self, bkt_kc_estimates):
        d = self.get_skill_distribution(bkt_kc_estimates)
        if not d:
            return -1
        return self._multinomial_draw(d)

    def frontend_constraint(self, bkt_kc_xai_estimates):
        if not callable(self.frontend_fn):
            return bkt_kc_xai_estimates
    
        pk = {skill: d.get("p_known", 1.0) for skill, d in bkt_kc_xai_estimates.items()}
    
        out = self.frontend_fn(pk)

        if isinstance(out, dict):
            keep = {s for s, w in out.items() if w and w > 0}
        elif isinstance(out, (list, set, tuple)):
            keep = set(out)
        else:
            # unrecognized (or None): pass-through
            return bkt_kc_xai_estimates
    
        if not keep:
            return {}  # force caller to handle empty (return -1)

        return {s: bkt_kc_xai_estimates[s] for s in bkt_kc_xai_estimates.keys() if s in keep}


    def select_skill_with_strat(self, bkt_kc_xai_estimates, skill_history):
        # normalize inputs the strategy might expect
        xai = bkt_kc_xai_estimates
        pk = {s: d.get("p_known", 1.0) for s, d in xai.items()}
        unmastered = [s for s, p in pk.items() if p < self.threshold]
        if not unmastered:
            return -1
    
        fn = self.strategy_fn
        if not callable(fn):
            return random.choice(unmastered)
    
        # try a few likely signatures in order
        tried = [
            (fn, (xai, skill_history, self.threshold), {"threshold": self.threshold}),  # some might accept kw
            (fn, (xai, skill_history), {}),
            (fn, (xai,), {}),
            (fn, (pk, skill_history, self.threshold), {}),
            (fn, (pk, skill_history), {}),
            (fn, (pk,), {}),
        ]
    
        result = None
        for f, args, kwargs in tried:
            try:
                result = f(*args, **kwargs)
                break
            except TypeError:
                continue
    
        # normalize the result to a single skill
        if result is None:
            return random.choice(unmastered)
        if isinstance(result, str):
            return result if result in xai else random.choice(unmastered)
        if isinstance(result, (list, tuple, set)):
            cand = [s for s in result if s in xai]
            return random.choice(cand) if cand else random.choice(unmastered)
        # if a dict of scores/probs, pick argmax
        if isinstance(result, dict):
            cand = [k for k in result.keys() if k in xai]
            if cand:
                return max(cand, key=lambda k: result[k])
        return random.choice(unmastered)


    def _select_problem_focus_only(self, bkt_kc_estimates, focus_skill):
        d = self.get_focus_scores(bkt_kc_estimates, focus_skill)
        d = {pid: sc for pid, sc in d.items() if sc > 0}
        pid = self._multinomial_draw(d)
        self.problem_pool.mark_problem(pid)
        return pid

    def _select_problem_with_difficulty(self, bkt_kc_estimates, focus_skill, prefer_easier=True):
        d = self.get_difficulty_scores(bkt_kc_estimates, focus_skill, prefer_easier)
        d = {pid: sc for pid, sc in d.items() if sc > 0}
        items = sorted(d.items())
        keys = [k for k, _ in items]
        probs = np.array([p for _, p in items], dtype=float)
        probs = probs / probs.sum()
        pid = np.random.choice(keys, 1, p=probs)[0]
        self.problem_pool.mark_problem(pid)
        return pid

    def select_problem(self, bkt_kc_estimates, skill_history, problem_history):
        xai_calc = XAI_Estimates(self.problem_pool, self.bkt_inf, self.kc_scope)
        bkt_kc_xai_estimates = xai_calc.get_estimates(bkt_kc_estimates)
        selected_skills_info = self.frontend_constraint(bkt_kc_xai_estimates)
        if not selected_skills_info:
            return -1, None, None
        focus_skill = self.select_skill_with_strat(selected_skills_info, skill_history)
        if focus_skill == -1:
            return -1, None, None
        if self.algo_constraint == "prefer_easier":
            pid = self._select_problem_with_difficulty(bkt_kc_estimates, focus_skill, True)
        elif self.algo_constraint == "prefer_harder":
            pid = self._select_problem_with_difficulty(bkt_kc_estimates, focus_skill, False)
        else:
            pid = self._select_problem_focus_only(bkt_kc_estimates, focus_skill)
        return pid, self.problem_pool.problems[pid], focus_skill


def available_strategies():
    return [name for name, fn in STRATEGY_MAP.items() if callable(fn)] or ["select_random"]

def available_frontends():
    names = [k for k, v in FRONTEND_MAP.items() if v is None or callable(v)]
    return names if names else ["none"]

def available_algos():
    return list(ALGO_CONSTRAINTS)

def make_scheduler(
    problem_path,
    bkt_inf: BKTInference,
    strategy="select_random",
    frontend_constraint="none",
    algo_constraint="none",
    threshold=0.95,
    kc_scope=None,
):
    return MySampleSelectionStrategyScheduler(
        problem_path=problem_path,
        bkt_inf=bkt_inf,
        threshold=threshold,
        strategy=strategy,
        frontend_constraint=frontend_constraint,
        algo_constraint=algo_constraint,
        kc_scope=kc_scope,
    )

def make_schedulers_grid(
    problem_path,
    bkt_inf: BKTInference,
    strategies=None,
    frontends=None,
    algos=None,
    thresholds=None,
    kc_scope=None,
):
    strategies = strategies or available_strategies()
    frontends = frontends or available_frontends()
    algos = algos or available_algos()
    thresholds = thresholds or [0.95]
    schedulers = {}
    for s, f, a, t in product(strategies, frontends, algos, thresholds):
        key = (s, f, a, t)
        schedulers[key] = make_scheduler(
            problem_path=problem_path,
            bkt_inf=bkt_inf,
            strategy=s,
            frontend_constraint=f,
            algo_constraint=a,
            threshold=t,
            kc_scope=kc_scope,
        )
    return schedulers

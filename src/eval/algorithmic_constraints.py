
"""random selection based on selected skill"""
def select_problem_w_algoconstraint(self, bkt_kc_estimates, focus_skill):
        d = self.get_focus_scores(bkt_kc_estimates, focus_skill)
        d = {p_id: score for p_id, score in d.items() if score > 0}
        sorted_items = sorted(d.items())  # This sorts by key
        sorted_keys = [item[0] for item in sorted_items] # sorted keys
        draw = np.random.choice(sorted_keys, 1)[0]
        self.problem_pool.mark_problem(draw)
        return draw

"""selection based on difficulty"""
def select_problem_w_algoconstraint(self, bkt_kc_estimates, focus_skill):
        d = self.get_difficulty_scores(bkt_kc_estimates, focus_skill)

        d = {p_id: score for p_id, score in d.items() if score > 0}
        sorted_items = sorted(d.items())  # This sorts by key
        sorted_keys = [item[0] for item in sorted_items] # sorted keys
        sorted_probabilities = [item[1] for item in sorted_items]

        # Ensure the probabilities sum to 1
        sorted_probabilities = np.array(sorted_probabilities)
        sorted_probabilities /= sorted_probabilities.sum()

        draw = np.random.choice(sorted_keys, 1, p=sorted_probabilities)[0]
        self.problem_pool.mark_problem(draw)

        return draw
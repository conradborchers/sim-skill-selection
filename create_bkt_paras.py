import pandas as pd
import os
import json

# skill_names = ['Enter-a-given-x-value', 'name_units', 'name_quantities',
#        'Given-x-value-Identify-y-value', 'Enter-a-given-y-value',
#        'calculate_y_given_x', 'Given-y-value-Identify-x-value',
#         'enter_given_x',
#        'Identify-unit-measure-for-Independent-variable',
#        'Identify-unit-measure-for-Dependent-variable',
#        'Identify-Dependent-Variable', 'Identify-Independent-Variable',
#        'draw_a_line',
#        'Given-x-identify-y-interpolation', 'Identify-step-number-on-y-axis', 'Identify-step-number-between-y-coordinate-and-given-point', 'Identify-step-length-on-y-axis',
#        'plot_points_given_coords', 'plot_points_on_line_given_y',
#        'plot_points_given_coords',
#        'Given-y-identify-x-interpolation', 'Identify-step-number-on-y-axis', 'Identify-step-number-between-y-coordinate-and-given-point', 'Identify-step-length-on-y-axis',
#        'Identify-step-number-on-y-axis', 'Identify-step-length-on-y-axis',
#        'Identify-step-number-between-y-coordinate-and-given-point',
#        'Given-x-identify-y-interpolation', 'plot_points_on_line_given_y']

# skill_names = list(set(skill_names))
# """['Identify-unit-measure-for-Dependent-variable', 'Identify-Independent-Variable', 'plot_points_on_line_given_y', 'plot_points_given_coords', 'Given-x-identify-y-interpolation', 'enter_given_x', 'Given-y-value-Identify-x-value', 'Given-x-value-Identify-y-value', 'Enter-a-given-x-value', 'Identify-step-length-on-y-axis', 'Identify-step-number-on-y-axis', 'Identify-unit-measure-for-Independent-variable', 'name_units', 'enter_given_y', 'Identify-Dependent-Variable', 'calculate_y_given_x', 'Enter-a-given-y-value', 'name_quantities', 'draw_a_line', 'Identify-step-number-between-y-coordinate-and-given-point', 'Given-y-identify-x-interpolation', 'determine_x_off_point', 'find_equation']"""
# # print(skill_names)

# with open("ds6555_student_step_2025_0730_111918/ds6555_new_alg.txt", "r") as file:
#     problems = json.load(file)

# rel_skills = []

# for problem in problems.values():
#     for step in problem:
#         for skill in step:
#             if not skill in rel_skills:
#                 rel_skills.append(skill)

# print(rel_skills) 
# """['Given-x-value-Identify-y-value', 'Given-x-identify-y-interpolation', 'Identify-step-number-on-y-axis', 'Identify-step-number-between-y-coordinate-and-given-point', 'Identify-step-length-on-y-axis', 'Enter-a-given-y-value', 'Given-y-value-Identify-x-value', 'Enter-a-given-x-value', 'name_quantities', 'plot_points_given_coords', 'name_units', 'draw_a_line', 'Identify-Independent-Variable', 'Identify-unit-measure-for-Independent-variable', 'Identify-Dependent-Variable', 'Identify-unit-measure-for-Dependent-variable', 'plot_points_on_line_given_y', 'enter_given_y', 'determine_x_off_point', 'find_equation', 'Given-y-identify-x-interpolation']"""
# skill_names = rel_skills

# skill_names = ['Given-x-value-Identify-y-value', 'Identify-step-number-between-y-coordinate-and-given-point', 'Identify-step-length-on-y-axis', 'Given-x-identify-y-interpolation', 'Identify-step-number-on-y-axis', 'Given-y-value-Identify-x-value', 'Enter-a-given-x-value', 'Enter-a-given-y-value', 'plot_points_given_coords', 'name_quantities', 'draw_a_line', 'name_units', 'Given-y-identify-x-interpolation']

skill_names = [
            "cancel-const",
            "combine-like-const",
            "subtraction-const",
            "division-simple",
            "divide",
            "division-complex", 
            "cancel-var", 
            "combine-like-var", 
            "subtraction-var"
        ]

data = []
for skill in skill_names:
    data.append({
        "Skill name": skill,
        "Category": "equation_solving",
        "P-Known": 0.25,
        "P-Learn": 0.2,
        "P-Guess": 0.2,
        "P-Slip": 0.1
    })


df = pd.DataFrame(data)

folder_path = "ds3"
file_name = "bkt_paras.csv"
file_path = os.path.join(folder_path, file_name)

os.makedirs(folder_path, exist_ok=True)

df.to_csv(file_path, index=False)


data2 = []
for skill in skill_names:
    data2.append({
        "name": skill,
        "category": "equation_solving",
        "intercept": 0.638,
        "slope": 0.09
    })


df = pd.DataFrame(data2)

folder_path = "ds3"
file_name = "afm_paras.csv"
file_path = os.path.join(folder_path, file_name)

os.makedirs(folder_path, exist_ok=True)

df.to_csv(file_path, index=False)



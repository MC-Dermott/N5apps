"""Best Value as its own question type (the same questions also sit inside Ratio and Proportion)."""
import random

from topics.numeracy.direct_proportion import _l2_count_question, _l2_weight_question, _l3_conversion_value


def _named(question):
    question.question_type = "Best Value"
    return question


def generate_best_value_l1(calc_mode=False):
    return _named(_l2_count_question(calc_mode=calc_mode))


def generate_best_value_l2(calc_mode=False):
    return _named(_l2_weight_question(calc_mode=calc_mode))


def generate_best_value_l3(calc_mode=False):
    # g against kg needs a calculator: there is no clean-divisor version
    return _named(_l3_conversion_value())


def generate_best_value_question(calc_mode=False):
    levels = [generate_best_value_l1, generate_best_value_l2]
    if not calc_mode:
        levels.append(generate_best_value_l3)
    return random.choice(levels)(calc_mode=calc_mode)

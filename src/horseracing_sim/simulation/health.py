from ..constants import Strategy
from ..modifiers import STRAT_HP


def calc_max_hp(strategy: Strategy, stamina_stat: float, course_dist: int) -> float:
    return 0.8 * STRAT_HP[strategy] * stamina_stat + course_dist

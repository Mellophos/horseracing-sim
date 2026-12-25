from enum import Enum, unique
import random
from typing import Literal


@unique
class Grade(Enum):
    G = 1
    F = 2
    E = 3
    D = 4
    C = 5
    B = 6
    A = 7
    S = 8


StrategySelectionMode = Literal["random", "best", "weighted"]


@unique
class Strategy(Enum):
    RUNAWAY = 0
    FRONT = 1
    PACE = 2
    LATE = 3
    END = 4

    @classmethod
    def choose(
            cls,
            mode: StrategySelectionMode,
            strategy_aptitudes: dict["Strategy", Grade],
            *,
            seed: int | None = None
    ) -> "Strategy":
        rng = random.Random(seed)

        if not isinstance(strategy_aptitudes, dict):
            raise ValueError("strategy aptitudes must be a dictionary")

        if not all(
                isinstance(strat, Strategy)
                and isinstance(grade, Grade)
                for strat, grade in strategy_aptitudes.items()
        ):
            raise ValueError("Invalid strategy aptitudes")

        if mode == 'random':
            return rng.choice(list(Strategy))

        if mode == 'best':
            best_grade = max(
                strategy_aptitudes.values(),
                key=lambda grade: grade.value
            )
            best_strategies = [
                strategy
                for strategy, grade in strategy_aptitudes.items()
                if grade == best_grade
            ]
            return rng.choice(best_strategies)

        if mode == 'weighted':
            strategies = list(strategy_aptitudes)
            weights = [strategy_aptitudes[strategy].value
                       for strategy in strategies]
            return rng.choices(strategies, weights=weights, k=1)[0]
        raise ValueError(  # type: ignore[unreachable-code]
            f'Unknown strategy selection mode: {mode!r}')


@unique
class Mood(Enum):
    AWFUL = 0
    BAD = 1
    NORMAL = 2
    GOOD = 3
    GREAT = 4

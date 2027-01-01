"""Game objects and the rules for moving paddles. No rendering, no I/O."""

from dataclasses import dataclass, field
from enum import Enum, IntEnum

from pongclone import config


class Side(Enum):
    """A (left) or B (right)."""

    A = "A"
    B = "B"

    @property
    def other(self) -> Side:
        return Side.B if self is Side.A else Side.A


class GameMode(IntEnum):
    CLASSIC = 0
    ADVANCED = 1


class AIMode(IntEnum):
    SIMPLE = 0
    PREDICTIVE = 1


class Direction(Enum):
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"

    @property
    def is_vertical(self) -> bool:
        return self in (Direction.UP, Direction.DOWN)


@dataclass(frozen=True)
class Settings:
    """What the start-up dialogs choose."""

    players: int = 1
    mode: GameMode = GameMode.CLASSIC
    ai: AIMode = AIMode.SIMPLE

    def __post_init__(self) -> None:
        if self.players not in (0, 1, 2):
            raise ValueError(f"players must be 0, 1 or 2, not {self.players}")

    @property
    def advanced(self) -> bool:
        return self.mode is GameMode.ADVANCED

    def is_human(self, side: Side) -> bool:
        return self.players >= 1 if side is Side.A else self.players == 2


@dataclass
class Ball:
    x: float = 0.0
    y: float = 0.0
    dx: float = config.DEFAULT_BALL_SPEED
    dy: float = config.DEFAULT_BALL_SPEED


def home_x(side: Side) -> float:
    """A paddle's starting x: 50 units inside its baseline."""
    if side is Side.A:
        return config.LEFT_BORDER + config.PADDLE_INSET
    return config.RIGHT_BORDER - config.PADDLE_INSET


@dataclass
class Paddle:
    side: Side
    x: float = field(default=0.0)
    y: float = 0.0
    strength: float = config.STRENGTH_DEFAULT

    def __post_init__(self) -> None:
        if self.x == 0.0:
            self.x = home_x(self.side)

    @property
    def face_x(self) -> float:
        """The x of the face that meets the ball, on the net side."""
        offset = config.PADDLE_HALF_WIDTH
        return self.x + offset if self.side is Side.A else self.x - offset

    def move(self, direction: Direction, *, lateral_allowed: bool) -> None:
        """One 50-unit step, kept inside this paddle's area."""
        step = config.PADDLE_STEP
        match direction:
            case Direction.UP if self.y < config.TOP_BORDER - step:
                self.y += step
            case Direction.DOWN if self.y > config.BOTTOM_BORDER + step:
                self.y -= step
            case Direction.LEFT if lateral_allowed and self.x > self._min_x:
                self.x -= step
            case Direction.RIGHT if lateral_allowed and self.x < self._max_x:
                self.x += step
            case _:
                pass

    @property
    def _min_x(self) -> float:
        return home_x(Side.A) if self.side is Side.A else config.PADDLE_NET_GAP

    @property
    def _max_x(self) -> float:
        return -config.PADDLE_NET_GAP if self.side is Side.A else home_x(Side.B)

    def adjust_strength(self, *, stronger: bool) -> bool:
        """Double or halve the swing strength within 0.5-2.0; True when it changed."""
        if stronger and self.strength < config.STRENGTH_MAX:
            self.strength *= 2
            return True
        if not stronger and self.strength > config.STRENGTH_MIN:
            self.strength *= 0.5
            return True
        return False

    def moving_toward_net(self, direction: Direction) -> bool:
        return (self.side is Side.A and direction is Direction.RIGHT) or (
            self.side is Side.B and direction is Direction.LEFT
        )

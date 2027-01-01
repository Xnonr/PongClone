"""Court geometry and tuning constants, in turtle world units with (0, 0) at the centre."""

from typing import Final

# Court borders.
LEFT_BORDER: Final = -650.0
RIGHT_BORDER: Final = 650.0
TOP_BORDER: Final = 300.0
BOTTOM_BORDER: Final = -300.0

# The ball's centre bounces this far inside the top and bottom borders.
WALL_MARGIN: Final = 10.0
BALL_TOP: Final = TOP_BORDER - WALL_MARGIN
BALL_BOTTOM: Final = BOTTOM_BORDER + WALL_MARGIN

# Paddles.
PADDLE_INSET: Final = 50.0  # Start position, inside the baseline.
PADDLE_HALF_HEIGHT: Final = 50.0
PADDLE_HALF_WIDTH: Final = 10.0
PADDLE_STEP: Final = 50.0  # Distance moved by one command.
PADDLE_NET_GAP: Final = 50.0  # Closest a paddle may get to the net.

# Swing strength.
STRENGTH_DEFAULT: Final = 1.0
STRENGTH_MIN: Final = 0.5
STRENGTH_MAX: Final = 2.0

# Ball speed.
DEFAULT_BALL_SPEED: Final = 3.0
MAX_SPEED: Final = 3.0
MIN_DX: Final = 0.75
MIN_DY: Final = 0.5
# A hit at the paddle's edge (50 units off centre) multiplies dy by about 3.
CONTACT_ANGLE_DIVISOR: Final = 16.66

# Pushes the ball this far ahead of a paddle moving toward the net.
ANTI_TUNNEL_GAP: Final = 60.0

# AI.
AI_REACTION_FRAMES: Final = 26
AI_DEAD_ZONE: Final = 50.0
SIMPLE_AI_HOLD_DISTANCE: Final = 75.0
PREDICTION_WINDOW: Final = 5.0  # |x| below this counts as crossing the centre line.

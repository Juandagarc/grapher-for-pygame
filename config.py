import pygame

WIDTH = 1200
HEIGHT = 760

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (197, 204, 204)
GREEN = (10, 215, 10)
BUTTON_BORDER_COLOR = BLACK

COLOR_PALETTE = [
    BLACK,
    (205, 10, 10),
    (10, 10, 205),
    (10, 215, 10),
    (240, 240, 0),
    (0, 200, 255),
    (235, 0, 200),
    (128, 0, 128),
    (165, 82, 42),
    (255, 100, 0),
]

TOOLBAR_WIDTH = int(WIDTH * 0.07)
PALETTE_WIDTH = int(WIDTH * 0.07)
CANVAS_LEFT = TOOLBAR_WIDTH
CANVAS_WIDTH = WIDTH - TOOLBAR_WIDTH - PALETTE_WIDTH
CANVAS_RECT = pygame.Rect(CANVAS_LEFT, 0, CANVAS_WIDTH, HEIGHT)

BTN_WIDTH = 60
BTN_HEIGHT = 50
BTN_MARGIN = 10
BTN_BORDER_RADIUS = 8
BTN_BORDER_WIDTH = 4
BTN_ICON_SIZE = (40, 40)

TOOLS = {
    "pencil": "assets/pen.png",
    "line": None,
    "curve": None,
    "rectangle": None,
    "triangle": None,
    "polygon": None,
    "circle": None,
    "ellipse": None,
    "eraser": "assets/eraser.png",
    "clear": "assets/broom.png",
}

DEFAULT_LINE_WIDTH = 4
ERASER_WIDTH = 30
SHAPE_BORDER_WIDTH = DEFAULT_LINE_WIDTH
CURVE_CIRCLE_WIDTH = DEFAULT_LINE_WIDTH
SUPERSAMPLE_SCALE = 2

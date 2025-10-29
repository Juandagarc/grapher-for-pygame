# Grapher Refactor Ticket

This ticket describes a complete refactor of the Graficador project into a modular, maintainable Python package using Pygame. The goals are clarity, separation of concerns, testability, and ease of extension.

Summary

The project is reorganized into modules for configuration, drawing logic, UI, and application startup. Figures and canvas state are separated from UI concerns. The code follows simple object-oriented patterns and centralizes constants.

Goals

- Split responsibilities into clear modules
- Provide simple, well-documented classes for figures and canvas management
- Implement a toolbar and button system for tools and color selection
- Keep the code ready for future features such as undo/redo, save/load, and stroke width control

Proposed file structure

```
graficador_refactor/
├── assets/
│   ├── broom.png
│   ├── eraser.png
│   └── pen.png
├── config.py
├── drawing/
│   ├── __init__.py
│   ├── figures.py
│   └── canvas.py
├── ui/
│   ├── __init__.py
│   ├── button.py
│   └── toolbar.py
├── app.py
└── main.py
```

Configuration (config.py)

```python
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
SHAPE_BORDER_WIDTH = 4
CURVE_CIRCLE_WIDTH = 2
```

Drawing primitives (drawing/figures.py)

```python
import pygame
import math

from config import SHAPE_BORDER_WIDTH, CURVE_CIRCLE_WIDTH, ERASER_WIDTH, WHITE

class Figure:
    def __init__(self, color, width):
        self.color = color
        self.width = width

    def draw(self, screen):
        raise NotImplementedError

class PointFigure(Figure):
    def __init__(self, start_point, end_point, color, width):
        super().__init__(color, width)
        self.start_point = start_point
        self.end_point = end_point

class MultiPointFigure(Figure):
    def __init__(self, points, color, width):
        super().__init__(color, width)
        self.points = list(points) if points else []

class Line(PointFigure):
    def draw(self, screen):
        pygame.draw.line(screen, self.color, self.start_point, self.end_point, max(1, self.width))

class EraserLine(Line):
    def __init__(self, start_point, end_point):
        super().__init__(start_point, end_point, WHITE, ERASER_WIDTH)

class Rectangle(PointFigure):
    def draw(self, screen):
        left = min(self.start_point[0], self.end_point[0])
        top = min(self.start_point[1], self.end_point[1])
        width = abs(self.start_point[0] - self.end_point[0])
        height = abs(self.start_point[1] - self.end_point[1])
        rect = pygame.Rect(left, top, width, height)
        pygame.draw.rect(screen, self.color, rect, SHAPE_BORDER_WIDTH)

class Circle(PointFigure):
    def draw(self, screen):
        center = self.start_point
        radius_x = abs(self.start_point[0] - self.end_point[0])
        radius_y = abs(self.start_point[1] - self.end_point[1])
        radius = int(math.sqrt(radius_x**2 + radius_y**2))
        if radius >= CURVE_CIRCLE_WIDTH:
            pygame.draw.circle(screen, self.color, center, radius, CURVE_CIRCLE_WIDTH)

class Ellipse(PointFigure):
    def draw(self, screen):
        left = min(self.start_point[0], self.end_point[0])
        top = min(self.start_point[1], self.end_point[1])
        width = abs(self.start_point[0] - self.end_point[0])
        height = abs(self.start_point[1] - self.end_point[1])
        rect = pygame.Rect(left, top, width, height)
        if width >= CURVE_CIRCLE_WIDTH * 2 and height >= CURVE_CIRCLE_WIDTH * 2:
            pygame.draw.ellipse(screen, self.color, rect, CURVE_CIRCLE_WIDTH)

class Polygon(MultiPointFigure):
    def draw(self, screen):
        if len(self.points) > 1:
            pygame.draw.polygon(screen, self.color, self.points, SHAPE_BORDER_WIDTH)

class BezierCurve(MultiPointFigure):
    def draw(self, screen):
        if len(self.points) != 4:
            return
        steps = 50
        prev_point = None
        for i in range(steps + 1):
            t = i / steps
            x = int((1 - t)**3 * self.points[0][0] + 3 * (1 - t)**2 * t * self.points[1][0] + 3 * (1 - t) * t**2 * self.points[2][0] + t**3 * self.points[3][0])
            y = int((1 - t)**3 * self.points[0][1] + 3 * (1 - t)**2 * t * self.points[1][1] + 3 * (1 - t) * t**2 * self.points[2][1] + t**3 * self.points[3][1])
            current_point = (x, y)
            if prev_point:
                pygame.draw.line(screen, self.color, prev_point, current_point, max(1, self.width))
            prev_point = current_point
```

Canvas and interaction (drawing/canvas.py)

```python
import pygame
from config import CANVAS_RECT, WHITE, DEFAULT_LINE_WIDTH, SHAPE_BORDER_WIDTH, CURVE_CIRCLE_WIDTH
from drawing.figures import Line, EraserLine, Rectangle, Circle, Ellipse, Polygon, BezierCurve

class Canvas:
    def __init__(self, screen):
        self.screen = screen
        self.figures_drawn = []
        self.temp_points = []
        self.current_figure = None
        self.start_pos = None
        self.is_drawing = False

    def handle_mouse_down(self, pos, tool, color):
        if CANVAS_RECT.collidepoint(pos):
            self.is_drawing = True
            self.start_pos = pos
            if tool in ["pencil", "eraser"]:
                self.temp_points = [pos]
            elif tool in ["curve", "triangle", "polygon"]:
                self.temp_points.append(pos)
                if tool == "triangle" and len(self.temp_points) > 1:
                    self.current_figure = Polygon(self.temp_points, color, SHAPE_BORDER_WIDTH)
                elif tool == "polygon" and len(self.temp_points) > 1:
                    self.current_figure = Polygon(self.temp_points + [pos], color, SHAPE_BORDER_WIDTH)
            else:
                self.temp_points = [pos]

    def handle_mouse_motion(self, pos, tool, color):
        if self.is_drawing and CANVAS_RECT.collidepoint(pos):
            current_pos = pos
            if tool == "pencil":
                new_figure = Line(self.temp_points[-1], current_pos, color, DEFAULT_LINE_WIDTH)
                self.figures_drawn.append(new_figure)
                self.temp_points.append(current_pos)
            elif tool == "eraser":
                new_figure = EraserLine(self.temp_points[-1], current_pos)
                self.figures_drawn.append(new_figure)
                self.temp_points.append(current_pos)
            elif tool == "line":
                self.current_figure = Line(self.start_pos, current_pos, color, DEFAULT_LINE_WIDTH)
            elif tool == "rectangle":
                self.current_figure = Rectangle(self.start_pos, current_pos, color, SHAPE_BORDER_WIDTH)
            elif tool == "circle":
                self.current_figure = Circle(self.start_pos, current_pos, color, CURVE_CIRCLE_WIDTH)
            elif tool == "ellipse":
                self.current_figure = Ellipse(self.start_pos, current_pos, color, CURVE_CIRCLE_WIDTH)
            elif tool == "curve":
                temp_preview_points = self.temp_points + [current_pos] * (4 - len(self.temp_points))
                if len(temp_preview_points) == 4:
                    self.current_figure = BezierCurve(temp_preview_points, color, CURVE_CIRCLE_WIDTH)
            elif tool == "triangle" and len(self.temp_points) > 0:
                self.current_figure = Polygon(self.temp_points + [current_pos], color, SHAPE_BORDER_WIDTH)
            elif tool == "polygon" and len(self.temp_points) > 0:
                self.current_figure = Polygon(self.temp_points + [current_pos], color, SHAPE_BORDER_WIDTH)

    def handle_mouse_up(self, pos, tool):
        if self.is_drawing:
            if tool not in ["pencil", "eraser", "curve", "triangle", "polygon"]:
                if self.current_figure:
                    self.figures_drawn.append(self.current_figure)
            elif tool == "triangle" and len(self.temp_points) == 3:
                if self.current_figure:
                    self.figures_drawn.append(self.current_figure)
                self.temp_points.clear()
            elif tool == "curve" and len(self.temp_points) == 4:
                if self.current_figure:
                    self.figures_drawn.append(self.current_figure)
                self.temp_points.clear()
            self.is_drawing = False
            self.start_pos = None
            self.current_figure = None
            if tool not in ["curve", "triangle", "polygon"]:
                self.temp_points.clear()

    def handle_right_click(self, pos, tool, color):
        if tool == "polygon" and len(self.temp_points) > 1:
            final_polygon = Polygon(self.temp_points, color, SHAPE_BORDER_WIDTH)
            self.figures_drawn.append(final_polygon)
            self.temp_points.clear()
            self.is_drawing = False
            self.current_figure = None

    def draw(self, current_pos, tool, color):
        for figure in self.figures_drawn:
            figure.draw(self.screen)
        if self.is_drawing and self.current_figure:
            if tool == "polygon" and len(self.temp_points) > 0:
                preview_poly = Polygon(self.temp_points + [current_pos], color, SHAPE_BORDER_WIDTH)
                preview_poly.draw(self.screen)
            elif tool == "triangle" and len(self.temp_points) > 0:
                preview_tri = Polygon(self.temp_points + [current_pos], color, SHAPE_BORDER_WIDTH)
                preview_tri.draw(self.screen)
            elif tool == "curve" and len(self.temp_points) > 0:
                temp_preview_points = self.temp_points + [current_pos] * (4 - len(self.temp_points))
                if len(temp_preview_points) == 4:
                    preview_curve = BezierCurve(temp_preview_points, color, CURVE_CIRCLE_WIDTH)
                    preview_curve.draw(self.screen)
            elif self.current_figure:
                self.current_figure.draw(self.screen)
        if tool in ["curve", "triangle", "polygon"] and self.temp_points:
            for point in self.temp_points:
                pygame.draw.circle(self.screen, (255, 0, 0), point, 3)

    def clear_canvas(self):
        self.figures_drawn.clear()
        self.temp_points.clear()
        self.current_figure = None
        self.is_drawing = False
```

UI components (ui/button.py)

```python
import pygame
from config import BTN_BORDER_RADIUS, BTN_BORDER_WIDTH, BUTTON_BORDER_COLOR, GREEN, BTN_ICON_SIZE

class Button:
    def __init__(self, screen, x, y, width, height, color=None, value=None, icon_path=None, tooltip=""):
        self.screen = screen
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.value = value
        self.icon = None
        self.tooltip = tooltip
        self.is_selected = False
        if icon_path:
            try:
                self.icon = pygame.image.load(icon_path).convert_alpha()
                self.icon = pygame.transform.smoothscale(self.icon, BTN_ICON_SIZE)
            except pygame.error:
                self.icon = None

    def draw(self):
        if self.is_selected and self.value != "clear":
            inner_rect = self.rect.inflate(-BTN_BORDER_WIDTH*2, -BTN_BORDER_WIDTH*2)
            pygame.draw.rect(self.screen, GREEN, inner_rect, border_radius=BTN_BORDER_RADIUS - BTN_BORDER_WIDTH//2)
        if self.color:
            color_rect = self.rect.inflate(-BTN_BORDER_WIDTH * 3, -BTN_BORDER_WIDTH * 3)
            pygame.draw.rect(self.screen, self.color, color_rect, border_radius=BTN_BORDER_RADIUS - BTN_BORDER_WIDTH)
        pygame.draw.rect(self.screen, BUTTON_BORDER_COLOR, self.rect, BTN_BORDER_WIDTH, border_radius=BTN_BORDER_RADIUS)
        if self.icon:
            icon_rect = self.icon.get_rect(center=self.rect.center)
            self.screen.blit(self.icon, icon_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def set_selected(self, selected):
        self.is_selected = selected
```

Toolbar (ui/toolbar.py)

```python
import pygame
from config import TOOLBAR_WIDTH, PALETTE_WIDTH, HEIGHT, GRAY, BTN_WIDTH, BTN_HEIGHT, BTN_MARGIN, COLOR_PALETTE, TOOLS, WIDTH
from ui.button import Button
from drawing.figures import Line, BezierCurve, Rectangle, Polygon, Circle, Ellipse

class Toolbar:
    def __init__(self, screen):
        self.screen = screen
        self.tool_buttons = []
        self.color_buttons = []
        self._create_buttons()

    def _create_buttons(self):
        start_y = BTN_MARGIN
        tool_order = ["pencil", "line", "curve", "rectangle", "triangle", "polygon", "circle", "ellipse", "eraser", "clear"]
        for i, tool_name in enumerate(tool_order):
            icon_path = TOOLS.get(tool_name)
            btn = Button(self.screen, BTN_MARGIN, start_y + i * (BTN_HEIGHT + BTN_MARGIN), BTN_WIDTH, BTN_HEIGHT, value=tool_name, icon_path=icon_path)
            self.tool_buttons.append(btn)
        palette_start_x = WIDTH - PALETTE_WIDTH + BTN_MARGIN
        for i, color in enumerate(COLOR_PALETTE):
            btn = Button(self.screen, palette_start_x, start_y + i * (BTN_HEIGHT + BTN_MARGIN), BTN_WIDTH, BTN_HEIGHT, color=color, value=color)
            self.color_buttons.append(btn)

    def handle_click(self, pos):
        selected_tool = None
        selected_color = None
        for btn in self.tool_buttons:
            if btn.is_clicked(pos):
                selected_tool = btn.value
                break
        for btn in self.color_buttons:
            if btn.is_clicked(pos):
                selected_color = btn.value
                break
        return selected_tool, selected_color

    def set_active_tool(self, active_tool):
        for btn in self.tool_buttons:
            btn.set_selected(btn.value == active_tool)

    def draw(self):
        pygame.draw.rect(self.screen, GRAY, (0, 0, TOOLBAR_WIDTH, HEIGHT))
        pygame.draw.rect(self.screen, GRAY, (WIDTH - PALETTE_WIDTH, 0, PALETTE_WIDTH, HEIGHT))
        for btn in self.tool_buttons:
            btn.draw()
            self._draw_figure_icon(btn)
        for btn in self.color_buttons:
            btn.draw()

    def _draw_figure_icon(self, btn):
        if btn.icon is None and btn.value not in ["pencil", "eraser", "clear"]:
            center_x, center_y = btn.rect.center
            offset = 15
            start = (center_x - offset, center_y - offset)
            end = (center_x + offset, center_y + offset)
            p1 = (btn.rect.left + 10, btn.rect.bottom - 10)
            p2 = (btn.rect.centerx, btn.rect.top + 10)
            p3 = (btn.rect.right - 10, btn.rect.bottom - 10)
            if btn.value == "line":
                Line(start, end, (0,0,0), 3).draw(self.screen)
            elif btn.value == "rectangle":
                Rectangle(start, end, (0,0,0), 3).draw(self.screen)
            elif btn.value == "circle":
                Circle(btn.rect.center, (center_x + offset, center_y), (0,0,0), 2).draw(self.screen)
            elif btn.value == "ellipse":
                Ellipse(btn.rect.center, end, (0,0,0), 2).draw(self.screen)
            elif btn.value == "triangle":
                Polygon([p1,p2,p3], (0,0,0), 3).draw(self.screen)
            elif btn.value == "polygon":
                points = [
                    (center_x, btn.rect.top + 10),
                    (btn.rect.right - 10, center_y - 5),
                    (btn.rect.right - 15, btn.rect.bottom - 10),
                    (btn.rect.left + 15, btn.rect.bottom - 10),
                    (btn.rect.left + 10, center_y - 5)
                ]
                Polygon(points, (0,0,0), 3).draw(self.screen)
            elif btn.value == "curve":
                curve_points = [
                    (btn.rect.left + 10, btn.rect.top + 10),
                    (btn.rect.left + 5, btn.rect.bottom + 40),
                    (btn.rect.right - 5, btn.rect.top - 40),
                    (btn.rect.right - 10, btn.rect.bottom - 10)
                ]
                BezierCurve(curve_points, (0,0,0), 1).draw(self.screen)
```

Application core (app.py)

```python
import pygame
import sys
from config import WIDTH, HEIGHT, WHITE, BLACK
from ui.toolbar import Toolbar
from drawing.canvas import Canvas

class GraficadorApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Grapher")
        self.clock = pygame.time.Clock()
        self.toolbar = Toolbar(self.screen)
        self.canvas = Canvas(self.screen)
        self.current_tool = "pencil"
        self.current_color = BLACK
        self.toolbar.set_active_tool(self.current_tool)

    def run(self):
        running = True
        while running:
            current_mouse_pos = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        tool, color = self.toolbar.handle_click(current_mouse_pos)
                        if tool:
                            if tool == "clear":
                                self.canvas.clear_canvas()
                            else:
                                self.current_tool = tool
                                self.toolbar.set_active_tool(self.current_tool)
                                if tool in ["curve", "triangle", "polygon"]:
                                    self.canvas.temp_points.clear()
                                    self.canvas.current_figure = None
                                    self.canvas.is_drawing = False
                        elif color:
                            self.current_color = color
                        else:
                            self.canvas.handle_mouse_down(current_mouse_pos, self.current_tool, self.current_color)
                    elif event.button == 3:
                        self.canvas.handle_right_click(current_mouse_pos, self.current_tool, self.current_color)
                elif event.type == pygame.MOUSEMOTION:
                    self.canvas.handle_mouse_motion(current_mouse_pos, self.current_tool, self.current_color)
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.canvas.handle_mouse_up(current_mouse_pos, self.current_tool)
            self.screen.fill(WHITE)
            self.canvas.draw(current_mouse_pos, self.current_tool, self.current_color)
            self.toolbar.draw()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()
```

Entry point (main.py)

```python
from app import GraficadorApp

if __name__ == "__main__":
    app = GraficadorApp()
    app.run()
```

Assets

Place pen.png, eraser.png and broom.png in the assets/ folder. These are small icons used by the toolbar.

Notes and next steps

- Add unit tests for core canvas behavior.
- Add a UI control for stroke width.
- Implement undo/redo and save/load features.
- Consider packaging the project and adding a small installer script.

End of ticket

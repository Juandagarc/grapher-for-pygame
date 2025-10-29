import pygame
from config import CANVAS_RECT, DEFAULT_LINE_WIDTH, SHAPE_BORDER_WIDTH, CURVE_CIRCLE_WIDTH, SUPERSAMPLE_SCALE, WHITE
from drawing.figures import Line, EraserLine, Rectangle, Circle, Ellipse, Polygon, BezierCurve, SmoothStroke

class Canvas:
    def __init__(self, screen):
        self.screen = screen
        self.figures_drawn = []
        self.temp_points = []
        self.current_figure = None
        self.start_pos = None
        self.is_drawing = False

    def _to_local(self, pos):
        return (pos[0] - CANVAS_RECT.left, pos[1] - CANVAS_RECT.top)

    def handle_mouse_down(self, pos, tool, color):
        if CANVAS_RECT.collidepoint(pos):
            local = self._to_local(pos)
            self.is_drawing = True
            self.start_pos = local
            if tool in ["pencil", "eraser"]:
                self.temp_points = [local]
            elif tool == "triangle":
                self.temp_points.append(local)
                if len(self.temp_points) > 1:
                    self.current_figure = Polygon(self.temp_points, color, SHAPE_BORDER_WIDTH)
            elif tool == "polygon":
                proximity = 10
                if self.temp_points:
                    first = self.temp_points[0]
                    dx = local[0] - first[0]
                    dy = local[1] - first[1]
                    from math import hypot
                    if hypot(dx, dy) <= proximity and len(self.temp_points) > 2:
                        final_polygon = Polygon(self.temp_points, color, SHAPE_BORDER_WIDTH)
                        self.figures_drawn.append(final_polygon)
                        self.temp_points.clear()
                        self.current_figure = None
                        self.is_drawing = False
                        return
                self.temp_points.append(local)
                if len(self.temp_points) > 1:
                    self.current_figure = Polygon(self.temp_points + [local], color, SHAPE_BORDER_WIDTH)
            elif tool == "curve":
                self.temp_points.append(local)
            else:
                self.temp_points = [local]

    def handle_mouse_motion(self, pos, tool, color):
        if CANVAS_RECT.collidepoint(pos) and self.is_drawing:
            local = self._to_local(pos)
            current_pos = local
            if tool == "pencil":
                self.temp_points.append(current_pos)
                self.current_figure = SmoothStroke(self.temp_points, color, DEFAULT_LINE_WIDTH)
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
        if not CANVAS_RECT.collidepoint(pos):
            self.is_drawing = False
            self.start_pos = None
            self.current_figure = None
            self.temp_points.clear()
            return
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
            elif tool == "pencil":
                if self.current_figure:
                    self.figures_drawn.append(self.current_figure)
                self.temp_points.clear()
            self.is_drawing = False
            self.start_pos = None
            self.current_figure = None
            if tool not in ["curve", "triangle", "polygon"]:
                self.temp_points.clear()

    def handle_right_click(self, pos, tool, color):
        if CANVAS_RECT.collidepoint(pos):
            local = self._to_local(pos)
            if tool == "polygon" and len(self.temp_points) > 1:
                final_polygon = Polygon(self.temp_points, color, SHAPE_BORDER_WIDTH)
                self.figures_drawn.append(final_polygon)
                self.temp_points.clear()
                self.is_drawing = False
                self.current_figure = None

    def draw(self, current_pos, tool, color):
        scale = max(1, int(SUPERSAMPLE_SCALE))
        surf_w = CANVAS_RECT.width * scale
        surf_h = CANVAS_RECT.height * scale
        surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
        surf.fill(WHITE)
        for figure in self.figures_drawn:
            try:
                figure.draw(surf, scale=scale)
            except TypeError:
                figure.draw(surf)
        local_current = self._to_local(current_pos)
        if self.is_drawing and self.current_figure:
            if tool == "polygon" and len(self.temp_points) > 0:
                preview_poly = Polygon(self.temp_points + [local_current], color, SHAPE_BORDER_WIDTH)
                preview_poly.draw(surf, scale=scale)
            elif tool == "triangle" and len(self.temp_points) > 0:
                preview_tri = Polygon(self.temp_points + [local_current], color, SHAPE_BORDER_WIDTH)
                preview_tri.draw(surf, scale=scale)
            elif tool == "curve" and len(self.temp_points) > 0:
                temp_preview_points = self.temp_points + [local_current] * (4 - len(self.temp_points))
                if len(temp_preview_points) == 4:
                    preview_curve = BezierCurve(temp_preview_points, color, CURVE_CIRCLE_WIDTH)
                    preview_curve.draw(surf, scale=scale)
            elif self.current_figure:
                self.current_figure.draw(surf, scale=scale)
        if tool in ["curve", "triangle", "polygon"] and self.temp_points:
            for point in self.temp_points:
                pygame.draw.circle(surf, (255, 0, 0), (int(point[0] * scale), int(point[1] * scale)), max(2, 3 * scale))
            if tool == "polygon" and len(self.temp_points) > 2:
                first = self.temp_points[0]
                from math import hypot
                proximity = 10
                if hypot(local_current[0] - first[0], local_current[1] - first[1]) <= proximity:
                    pygame.draw.circle(surf, (0, 200, 0), (int(first[0] * scale), int(first[1] * scale)), max(4, 6 * scale), max(1, 2 * scale))
                else:
                    pygame.draw.circle(surf, (200, 0, 0), (int(first[0] * scale), int(first[1] * scale)), max(2, 4 * scale), max(1, 1 * scale))
        if scale == 1:
            self.screen.blit(surf, CANVAS_RECT.topleft)
        else:
            scaled = pygame.transform.smoothscale(surf, (CANVAS_RECT.width, CANVAS_RECT.height))
            self.screen.blit(scaled, CANVAS_RECT.topleft)

    def clear_canvas(self):
        self.figures_drawn.clear()
        self.temp_points.clear()
        self.current_figure = None
        self.is_drawing = False

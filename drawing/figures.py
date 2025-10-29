import pygame
import math
import pygame.gfxdraw as gfxdraw

from config import ERASER_WIDTH, WHITE

class Figure:
    def __init__(self, color, width):
        self.color = color
        self.width = width

    def draw(self, screen, scale=1):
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
    def draw(self, screen, scale=1):
        sw = max(1, int(self.width * scale))
        x1 = int(self.start_point[0] * scale)
        y1 = int(self.start_point[1] * scale)
        x2 = int(self.end_point[0] * scale)
        y2 = int(self.end_point[1] * scale)
        if sw <= 1:
            try:
                gfxdraw.aaline(screen, x1, y1, x2, y2, self.color)
            except Exception:
                pygame.draw.line(screen, self.color, (x1, y1), (x2, y2), 1)
        else:
            pygame.draw.line(screen, self.color, (x1, y1), (x2, y2), sw)
            try:
                gfxdraw.aaline(screen, x1, y1, x2, y2, self.color)
            except Exception:
                pass

class EraserLine(Line):
    def __init__(self, start_point, end_point):
        super().__init__(start_point, end_point, WHITE, ERASER_WIDTH)

class Rectangle(PointFigure):
    def draw(self, screen, scale=1):
        sw = max(1, int(self.width * scale))
        left = int(min(self.start_point[0], self.end_point[0]) * scale)
        top = int(min(self.start_point[1], self.end_point[1]) * scale)
        width = int(abs(self.start_point[0] - self.end_point[0]) * scale)
        height = int(abs(self.start_point[1] - self.end_point[1]) * scale)
        rect = pygame.Rect(left, top, width, height)
        if sw <= 1:
            try:
                p1 = (left, top)
                p2 = (left + width, top)
                p3 = (left + width, top + height)
                p4 = (left, top + height)
                gfxdraw.aaline(screen, p1[0], p1[1], p2[0], p2[1], self.color)
                gfxdraw.aaline(screen, p2[0], p2[1], p3[0], p3[1], self.color)
                gfxdraw.aaline(screen, p3[0], p3[1], p4[0], p4[1], self.color)
                gfxdraw.aaline(screen, p4[0], p4[1], p1[0], p1[1], self.color)
            except Exception:
                pygame.draw.rect(screen, self.color, rect, sw)
        else:
            pygame.draw.rect(screen, self.color, rect, sw)
            try:
                p1 = (left, top)
                p2 = (left + width, top)
                p3 = (left + width, top + height)
                p4 = (left, top + height)
                gfxdraw.aaline(screen, p1[0], p1[1], p2[0], p2[1], self.color)
                gfxdraw.aaline(screen, p2[0], p2[1], p3[0], p3[1], self.color)
                gfxdraw.aaline(screen, p3[0], p3[1], p4[0], p4[1], self.color)
                gfxdraw.aaline(screen, p4[0], p4[1], p1[0], p1[1], self.color)
            except Exception:
                pass

class Circle(PointFigure):
    def draw(self, screen, scale=1):
        sw = max(1, int(self.width * scale))
        center = (int(self.start_point[0] * scale), int(self.start_point[1] * scale))
        dx = self.end_point[0] - self.start_point[0]
        dy = self.end_point[1] - self.start_point[1]
        radius = int(math.hypot(dx, dy) * scale)
        if radius <= 0:
            return
        if sw <= 1:
            try:
                gfxdraw.aacircle(screen, center[0], center[1], radius, self.color)
            except Exception:
                pygame.draw.circle(screen, self.color, center, radius, 1)
        else:
            pygame.draw.circle(screen, self.color, center, radius, sw)
            try:
                gfxdraw.aacircle(screen, center[0], center[1], radius, self.color)
            except Exception:
                pass

class Ellipse(PointFigure):
    def draw(self, screen, scale=1):
        sw = max(1, int(self.width * scale))
        left = int(min(self.start_point[0], self.end_point[0]) * scale)
        top = int(min(self.start_point[1], self.end_point[1]) * scale)
        width = int(abs(self.start_point[0] - self.end_point[0]) * scale)
        height = int(abs(self.start_point[1] - self.end_point[1]) * scale)
        if width <= 0 or height <= 0:
            return
        rect = pygame.Rect(left, top, width, height)
        rx = max(1, width // 2)
        ry = max(1, height // 2)
        if sw <= 1:
            try:
                gfxdraw.aaellipse(screen, rect.centerx, rect.centery, rx, ry, self.color)
            except Exception:
                pygame.draw.ellipse(screen, self.color, rect, 1)
        else:
            pygame.draw.ellipse(screen, self.color, rect, sw)
            try:
                gfxdraw.aaellipse(screen, rect.centerx, rect.centery, rx, ry, self.color)
            except Exception:
                pass

class Polygon(MultiPointFigure):
    def draw(self, screen, scale=1):
        if len(self.points) > 1:
            pts = [(int(p[0] * scale), int(p[1] * scale)) for p in self.points]
            sw = max(1, int(self.width * scale))
            if sw <= 1:
                try:
                    gfxdraw.aapolygon(screen, pts, self.color)
                except Exception:
                    pygame.draw.polygon(screen, self.color, pts, 0 if len(pts) > 2 and self.width == 0 else 1)
            else:
                pygame.draw.polygon(screen, self.color, pts, sw)
                try:
                    gfxdraw.aapolygon(screen, pts, self.color)
                except Exception:
                    pass

class BezierCurve(MultiPointFigure):
    def draw(self, screen, scale=1):
        if len(self.points) != 4:
            return
        steps = 50
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t)**3 * self.points[0][0] + 3 * (1 - t)**2 * t * self.points[1][0] + 3 * (1 - t) * t**2 * self.points[2][0] + t**3 * self.points[3][0]
            y = (1 - t)**3 * self.points[0][1] + 3 * (1 - t)**2 * t * self.points[1][1] + 3 * (1 - t) * t**2 * self.points[2][1] + t**3 * self.points[3][1]
            pts.append((int(x * scale), int(y * scale)))
        sw = max(1, int(self.width * scale))
        if sw <= 1:
            try:
                pygame.draw.aalines(screen, self.color, False, pts)
            except Exception:
                prev_point = None
                for p in pts:
                    if prev_point:
                        pygame.draw.line(screen, self.color, prev_point, p, 1)
                    prev_point = p
        else:
            try:
                pygame.draw.aalines(screen, self.color, False, pts)
            except Exception:
                pass
            for i in range(len(pts) - 1):
                pygame.draw.line(screen, self.color, pts[i], pts[i + 1], sw)

class SmoothStroke(MultiPointFigure):
    def draw(self, screen, scale=1):
        if len(self.points) < 2:
            return
        def cr_point(p0, p1, p2, p3, t):
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            return (int(x * scale), int(y * scale))
        pts = []
        steps_per_segment = max(2, 6 - (self.width // 3))
        n = len(self.points)
        for i in range(n - 1):
            p0 = self.points[i - 1] if i - 1 >= 0 else self.points[i]
            p1 = self.points[i]
            p2 = self.points[i + 1]
            p3 = self.points[i + 2] if i + 2 < n else self.points[i + 1]
            for s in range(steps_per_segment):
                t = s / steps_per_segment
                pts.append(cr_point(p0, p1, p2, p3, t))
        pts.append((int(self.points[-1][0] * scale), int(self.points[-1][1] * scale)))
        sw = max(1, int(self.width * scale))
        if sw <= 1:
            try:
                pygame.draw.aalines(screen, self.color, False, pts)
            except Exception:
                prev = None
                for p in pts:
                    if prev:
                        pygame.draw.line(screen, self.color, prev, p, 1)
                    prev = p
        else:
            try:
                pygame.draw.aalines(screen, self.color, False, pts)
            except Exception:
                pass
            for i in range(len(pts) - 1):
                pygame.draw.line(screen, self.color, pts[i], pts[i + 1], sw)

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
                ellipse_start = (center_x - offset, center_y - int(offset * 0.6))
                ellipse_end = (center_x + offset, center_y + int(offset * 0.6))
                Ellipse(ellipse_start, ellipse_end, (0,0,0), 2).draw(self.screen)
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

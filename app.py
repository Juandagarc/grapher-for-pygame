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


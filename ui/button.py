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


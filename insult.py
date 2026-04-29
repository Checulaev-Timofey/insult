import pygame
import random
import math
import sys

pygame.init()

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
BACKGROUND_COLOR = (20, 20, 30)
GOAL_COLOR = (100, 200, 255)
GRAPH_COLOR = (0, 255, 100)
TEXT_COLOR = (255, 255, 255)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Анализ восстановления после инсульта: Тренировка моторики")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)


def draw_graph(surface, data, x, y, width, height):
    """Рисует график восстановления на основе списка данных."""
    if len(data) < 2:
        return
    max_points = width // 5
    if len(data) > max_points:
        plot_data = data[-max_points:]
    else:
        plot_data = data[:]

    max_val = max(plot_data) if max(plot_data) > 0 else 1
    min_val = min(plot_data) if min(plot_data) < 0 else 0
    val_range = max_val - min_val if max_val != min_val else 1

    points = []
    for i, val in enumerate(plot_data):
        screen_x = x + i * (width / max(len(plot_data), 2))
        normalized_y = (val - min_val) / val_range
        screen_y = y + height - (normalized_y * height)
        points.append((screen_x, screen_y))

    if len(points) > 1:
        pygame.draw.lines(surface, GRAPH_COLOR, False, points, 3)

    perf_text = font.render(f"Точность: {round(val, 1) if val < 100 else 'Макс'}%", True, TEXT_COLOR)
    surface.blit(perf_text, (x + 10, y - 25))


class TargetCircle:
    """Цель, на которую нужно нажать."""

    def __init__(self):
        self.radius = 25
        self.x = random.randint(self.radius, SCREEN_WIDTH - 300 - self.radius)
        self.y = random.randint(self.radius, SCREEN_HEIGHT - 100 - self.radius)
        self.active = True
        self.creation_time = pygame.time.get_ticks()

    def draw(self, surface):
        if self.active:
            # Эффект пульсации (легкое изменение размера для динамики)
            time_alive = pygame.time.get_ticks() - self.creation_time
            pulse = (math.sin(time_alive * 0.008) * 2) + 25
            draw_radius = max(15, min(self.radius + 3, pulse))
            pygame.draw.circle(surface, GOAL_COLOR, (self.x, self.y), draw_radius)
            pygame.draw.circle(surface, (255, 255, 255), (self.x, self.y), draw_radius, 2)

    def check_click(self, pos):
        if self.active:
            dist = math.hypot(pos[0] - self.x, pos[1] - self.y)
            if dist <= self.radius:
                self.active = False
                return True
        return False


def main():
    targets = []
    score = 0
    attempts = 0
    performance_history = [0]
    last_target_spawn = pygame.time.get_ticks()
    running = True

    spawn_delay = 1200
    min_spawn = 500
    max_spawn = 1500

    while running:
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                hit = False
                for t in targets:
                    if t.check_click(event.pos):
                        score += 1
                        attempts += 1
                        hit = True
                        break
                if not hit and attempts > 0:
                    attempts += 1

                if attempts > 0:
                    accuracy = (score / attempts) * 100


                    performance_history.append(accuracy)
                    if accuracy > 85:
                        spawn_delay = max(min_spawn, spawn_delay - 10)
                    elif accuracy < 40:
                        spawn_delay = min(max_spawn, spawn_delay + 20)

        if current_time - last_target_spawn > spawn_delay and len(targets) < 8:
            targets.append(TargetCircle())
            last_target_spawn = current_time

        targets = [t for t in targets if t.active or (current_time - t.creation_time < 3000)]

        screen.fill(BACKGROUND_COLOR)

        game_rect = pygame.Rect(0, 0, SCREEN_WIDTH - 280, SCREEN_HEIGHT - 50)
        for t in targets:
            t.draw(screen)


        info_x = SCREEN_WIDTH - 260
        panel_rect = pygame.Rect(info_x, 20, 240, SCREEN_HEIGHT - 60)
        pygame.draw.rect(screen, (40, 40, 50), panel_rect, border_radius=12)
        pygame.draw.rect(screen, (80, 80, 100), panel_rect, 2, border_radius=12)


        acc = (score / attempts) * 100 if attempts > 0 else 0
        stat_lines = [
            f"Попыток: {attempts}",
            f"Успехов: {score}",
            f"Точность: {round(acc, 1)}%",
            f"Скорость: {round(1500 / spawn_delay if spawn_delay > 0 else 999, 1)}x",
            "",
            "Статус:",
            "Восстановление" if acc > 70 else "Адаптация" if acc > 30 else "Слабая активность" if acc > 10 else "Требуется внимание"
        ]

        y_offset = 40
        for line in stat_lines:
            text_surf = font.render(line, True, TEXT_COLOR)
            screen.blit(text_surf, (info_x + 15, y_offset))
            y_offset += 35

        graph_x = 30
        graph_y = SCREEN_HEIGHT - 150
        graph_w = SCREEN_WIDTH - 320
        graph_h = 100

        pygame.draw.rect(screen, (0, 0, 0, 100), (graph_x, graph_y, graph_w, graph_h))
        pygame.draw.rect(screen, (100, 100, 120), (graph_x, graph_y, graph_w, graph_h), 2)

        if len(performance_history) > 1:
            draw_graph(screen, performance_history, graph_x, graph_y, graph_w, graph_h)

        title_surf = font.render("Динамика точности восстановления (%)", True, GRAPH_COLOR)
        screen.blit(title_surf, (graph_x, graph_y - 50))

        for level in [25, 50, 75]:
            line_y = graph_y + graph_h - (level / 100) * graph_h
            pygame.draw.line(screen, (60, 60, 80), (graph_x, line_y), (graph_x + graph_w, line_y), 1)
            label = font.render(str(level), True, (150, 150, 170))
            screen.blit(label, (graph_x - 25, line_y - 10))

        help_text = font.render("Нажимай на синие круги для тренировки реакции", True, (180, 180, 200))
        screen.blit(help_text, (30, SCREEN_HEIGHT - 40))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
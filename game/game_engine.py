import pygame
import os # Import the os module to handle file paths
from .paddle import Paddle
from .ball import Ball

# --- Initialize the mixer ---
pygame.mixer.init()

# --- Build robust file paths ---
# This finds the main 'ping-pong' directory and creates correct paths to the sound files
try:
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    PADDLE_SOUND_PATH = os.path.join(project_root, "paddle_hit.wav")
    WALL_SOUND_PATH = os.path.join(project_root, "wall_bounce.wav")
    SCORE_SOUND_PATH = os.path.join(project_root, "score.wav")
    SOUND_FILES_EXIST = True
except Exception as e:
    print(f"Error setting up sound paths: {e}")
    SOUND_FILES_EXIST = False

# Game Engine
WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        self.player_score = 0
        self.ai_score = 0
        self.winning_score = 5

        self.score_font = pygame.font.SysFont("Arial", 30)
        self.win_font = pygame.font.SysFont("Arial", 50)
        self.menu_font = pygame.font.SysFont("Arial", 25)

        self.game_over = False
        self.winner_text = ""

        # --- Load Sound Effects using the new paths ---
        self.paddle_sound = None
        self.wall_sound = None
        self.score_sound = None
        if SOUND_FILES_EXIST:
            try:
                self.paddle_sound = pygame.mixer.Sound(PADDLE_SOUND_PATH)
                self.wall_sound = pygame.mixer.Sound(WALL_SOUND_PATH)
                self.score_sound = pygame.mixer.Sound(SCORE_SOUND_PATH)
            except pygame.error as e:
                print(f"Warning: Could not load one or more sound files: {e}")
                print("The game will run without sounds.")


    def handle_input(self):
        if not self.game_over:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_w]:
                self.player.move(-10, self.height)
            if keys[pygame.K_s]:
                self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return

        self.ball.move()
        self.check_wall_collision()
        self.check_ball_paddle_collision()

        if self.ball.x <= 0:
            self.ai_score += 1
            if self.score_sound: self.score_sound.play()
            self.ball.reset()
        elif self.ball.x >= self.width:
            self.player_score += 1
            if self.score_sound: self.score_sound.play()
            self.ball.reset()
        
        self.check_for_winner()
        self.ai.auto_track(self.ball, self.height)

    def check_wall_collision(self):
        if self.ball.y <= 0 or self.ball.y + self.ball.height >= self.height:
            self.ball.velocity_y *= -1
            if self.wall_sound: self.wall_sound.play()

    def check_ball_paddle_collision(self):
        if self.ball.rect().colliderect(self.player.rect()) and self.ball.velocity_x < 0:
            self.ball.velocity_x *= -1
            self.ball.x = self.player.x + self.player.width
            if self.paddle_sound: self.paddle_sound.play()
        if self.ball.rect().colliderect(self.ai.rect()) and self.ball.velocity_x > 0:
            self.ball.velocity_x *= -1
            self.ball.x = self.ai.x - self.ball.width
            if self.paddle_sound: self.paddle_sound.play()

    def check_for_winner(self):
        if self.player_score >= self.winning_score:
            self.winner_text = "Player Wins!"
            self.game_over = True
        elif self.ai_score >= self.winning_score:
            self.winner_text = "AI Wins!"
            self.game_over = True

    def reset_game(self, new_winning_score):
        self.winning_score = new_winning_score
        self.player_score = 0
        self.ai_score = 0
        self.ball.reset()
        self.player.y = self.height // 2 - self.paddle_height // 2
        self.ai.y = self.height // 2 - self.paddle_height // 2
        self.game_over = False
        self.winner_text = ""

    def render(self, screen):
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        player_text = self.score_font.render(str(self.player_score), True, WHITE)
        ai_text = self.score_font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))

        if self.game_over:
            win_surface = self.win_font.render(self.winner_text, True, WHITE)
            win_rect = win_surface.get_rect(center=(self.width / 2, self.height / 2 - 50))
            screen.blit(win_surface, win_rect)

            options = ["Press (3) for Best of 3", "Press (5) for Best of 5", "Press (7) for Best of 7", "Press (ESC) to Exit"]
            for i, option in enumerate(options):
                option_surface = self.menu_font.render(option, True, WHITE)
                option_rect = option_surface.get_rect(center=(self.width / 2, self.height / 2 + i * 40 + 20))
                screen.blit(option_surface, option_rect)


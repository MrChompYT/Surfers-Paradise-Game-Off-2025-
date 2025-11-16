import pygame
import math
import random
from enum import Enum

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors
COLOR_PINK = (255, 107, 157)
COLOR_ORANGE = (255, 165, 0)
COLOR_TEAL = (78, 205, 196)
COLOR_WHITE = (255, 255, 255)
COLOR_BLACK = (0, 0, 0)
COLOR_SKY_BLUE = (135, 206, 250)
COLOR_OCEAN_BLUE = (0, 105, 148)
COLOR_WAVE_WHITE = (255, 255, 255)
COLOR_SAND = (238, 203, 173)
COLOR_SAND_DARK = (194, 178, 128)
COLOR_GRAY = (100, 100, 100)
COLOR_DARK_GRAY = (50, 50, 50)

# Game constants
TRICK_COOLDOWN = 1000
COMBO_WINDOW = 500
BASE_TRICK_SCORE = 100
WAVE_SPACING = 150
WAVE_AMPLITUDE_MIN = 40
WAVE_AMPLITUDE_MAX = 70
WAVE_SPEED_MIN = 0.5
WAVE_SPEED_MAX = 1.0

class GameState(Enum):
    MAIN_MENU = 1
    SETTINGS = 2
    PLAYING = 3
    GAME_OVER = 4

class DisplayMode(Enum):
    WINDOWED = 1
    FULLSCREEN = 2
    BORDERLESS = 3

class MusicManager:
    def __init__(self):
        self.music_enabled = True
        self.volume = 0.5
        self.current_track = 0
        self.is_playing = False
        self.music_loaded = False
        
        # Try to load music files
        self.load_music()
    
    def load_music(self):
        """Load music files if available"""
        try:
            import os
            import sys
            
            # Get the correct path for bundled resources
            if getattr(sys, 'frozen', False):
                # Running as compiled executable
                application_path = sys._MEIPASS
            else:
                # Running as script
                application_path = os.path.dirname(os.path.abspath(__file__))
            
            music_files = [
                'surf_main_theme.wav',
                'surf_menu_music.wav',
                'music.wav',
                'music.mp3',
                'music.ogg'
            ]
            
            for music_file in music_files:
                music_path = os.path.join(application_path, music_file)
                if os.path.exists(music_path):
                    pygame.mixer.music.load(music_path)
                    pygame.mixer.music.set_volume(self.volume)
                    self.music_loaded = True
                    print(f"Music loaded: {music_file}")
                    break
            
            if not self.music_loaded:
                print("No music files found - game will run without music")
        except Exception as e:
            print(f"Could not load music: {e}")
            self.music_loaded = False
    
    def play(self):
        """Play music"""
        if self.music_enabled and not self.is_playing and self.music_loaded:
            try:
                pygame.mixer.music.play(-1)  # Loop forever
                self.is_playing = True
            except Exception as e:
                print(f"Could not play music: {e}")
                self.is_playing = False
    
    def stop(self):
        """Stop music"""
        try:
            pygame.mixer.music.stop()
            self.is_playing = False
        except:
            pass
    
    def set_volume(self, volume):
        """Set music volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        try:
            pygame.mixer.music.set_volume(self.volume)
        except:
            pass
    
    def toggle(self):
        """Toggle music on/off"""
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            self.play()
        else:
            self.stop()

class Wave:
    def __init__(self, index, num_waves, screen_height, bottom_y=None):
        self.index = index
        self.screen_height = screen_height
        
        self.amplitude = random.uniform(WAVE_AMPLITUDE_MIN, WAVE_AMPLITUDE_MAX)
        self.frequency = random.uniform(0.02, 0.04)
        self.speed = random.uniform(WAVE_SPEED_MIN, WAVE_SPEED_MAX)
        
        if bottom_y is None:
            base_y = screen_height - 100
            self.base_y = base_y - (index * WAVE_SPACING)
        else:
            self.base_y = bottom_y - WAVE_SPACING
        
        depth_factor = index / max(num_waves, 1)
        base_r = int(COLOR_TEAL[0] * (1 - depth_factor * 0.5) + COLOR_OCEAN_BLUE[0] * depth_factor)
        base_g = int(COLOR_TEAL[1] * (1 - depth_factor * 0.5) + COLOR_OCEAN_BLUE[1] * depth_factor)
        base_b = int(COLOR_TEAL[2] * (1 - depth_factor * 0.3) + COLOR_OCEAN_BLUE[2] * depth_factor)
        self.color = (base_r, base_g, base_b)
        
        self.x_offset = 0
        self.bottom_y = bottom_y if bottom_y else screen_height - 80
    
    def update(self, dt):
        self.x_offset += self.speed * (dt / 16.67)
    
    def get_y(self, x):
        return self.base_y + self.amplitude * math.sin(self.frequency * (x + self.x_offset))
    
    def get_slope(self, x):
        return self.amplitude * self.frequency * math.cos(self.frequency * (x + self.x_offset))
    
    def draw(self, screen):
        wave_points = []
        for x in range(0, SCREEN_WIDTH + 10, 2):
            y = self.get_y(x)
            wave_points.append((int(x), int(y)))
        
        if len(wave_points) > 1:
            # Ensure all points are valid integers
            fill_points = wave_points + [(SCREEN_WIDTH, int(self.bottom_y)), (0, int(self.bottom_y))]
            if len(fill_points) > 2:
                try:
                    pygame.draw.polygon(screen, self.color, fill_points)
                except:
                    pass
            
            lighter_color = tuple(min(255, c + 40) for c in self.color)
            try:
                pygame.draw.lines(screen, lighter_color, False, wave_points, 3)
            except:
                pass
            
            for i in range(0, len(wave_points) - 1, 6):
                x, y = wave_points[i]
                if i > 0 and i < len(wave_points) - 1:
                    prev_y = wave_points[i-1][1]
                    next_y = wave_points[i+1][1]
                    if y < prev_y and y < next_y:
                        continue
                    if y > prev_y and y > next_y:
                        for j in range(2):
                            foam_x = x + random.randint(-4, 4)
                            foam_y = y + random.randint(-2, 0)
                            foam_size = random.randint(2, 3)
                            foam_surf = pygame.Surface((foam_size * 2 + 2, foam_size * 2 + 2), pygame.SRCALPHA)
                            pygame.draw.circle(foam_surf, (*COLOR_WAVE_WHITE, 200), 
                                             (foam_size + 1, foam_size + 1), foam_size)
                            screen.blit(foam_surf, (int(foam_x) - foam_size - 1, int(foam_y) - foam_size - 1))

class Surfer:
    def __init__(self, index, wave, screen_width):
        self.index = index
        self.wave = wave
        self.screen_width = screen_width
        self.x = screen_width // 6 * (index + 1)
        self.y = 0
        
        hue = (index * 60) % 360
        self.color = self._hue_to_rgb(hue)
        
        self.last_trick_time = 0
        self.is_tricking = False
        self.trick_start_time = 0
        self.trick_duration = 200
        self.angle = 0
    
    def _hue_to_rgb(self, hue):
        hue = hue % 360
        if hue < 60:
            return (255, int(255 * hue / 60), 0)
        elif hue < 120:
            return (int(255 * (120 - hue) / 60), 255, 0)
        elif hue < 180:
            return (0, 255, int(255 * (hue - 120) / 60))
        elif hue < 240:
            return (0, int(255 * (240 - hue) / 60), 255)
        elif hue < 300:
            return (int(255 * (hue - 240) / 60), 0, 255)
        else:
            return (255, 0, int(255 * (360 - hue) / 60))
    
    def can_trick(self, current_time):
        return current_time - self.last_trick_time >= TRICK_COOLDOWN
    
    def perform_trick(self, current_time):
        if self.can_trick(current_time):
            self.last_trick_time = current_time
            self.is_tricking = True
            self.trick_start_time = current_time
            return True
        return False
    
    def update(self, dt, current_time):
        self.y = self.wave.get_y(self.x)
        slope = self.wave.get_slope(self.x)
        self.angle = math.atan(slope)
        
        if self.is_tricking:
            if current_time - self.trick_start_time >= self.trick_duration:
                self.is_tricking = False
    
    def draw(self, screen):
        surfer_width = 40
        surfer_height = 50
        surfer_surf = pygame.Surface((surfer_width, surfer_height), pygame.SRCALPHA)
        
        center_x = surfer_width // 2
        center_y = surfer_height // 2
        
        board_length = 35
        board_width = 8
        board_rect = pygame.Rect(center_x - board_length // 2, center_y - board_width // 2, 
                                 board_length, board_width)
        board_color = (222, 184, 135)
        pygame.draw.ellipse(surfer_surf, board_color, board_rect)
        pygame.draw.ellipse(surfer_surf, (139, 115, 85), board_rect, 2)
        
        head_radius = 5
        head_y = center_y - 15
        pygame.draw.circle(surfer_surf, (255, 220, 177), (center_x, head_y), head_radius)
        pygame.draw.circle(surfer_surf, COLOR_BLACK, (center_x, head_y), head_radius, 1)
        
        body_start_y = head_y + head_radius
        body_end_y = center_y + 5
        pygame.draw.line(surfer_surf, self.color, (center_x, body_start_y), (center_x, body_end_y), 3)
        
        arm_length = 12
        arm_angle = -0.5
        left_arm_end_x = center_x + int(arm_length * math.cos(arm_angle + math.pi))
        left_arm_end_y = body_start_y + 5 + int(arm_length * math.sin(arm_angle + math.pi))
        pygame.draw.line(surfer_surf, self.color, (center_x, body_start_y + 5), 
                        (left_arm_end_x, left_arm_end_y), 2)
        right_arm_end_x = center_x + int(arm_length * math.cos(arm_angle))
        right_arm_end_y = body_start_y + 5 + int(arm_length * math.sin(arm_angle))
        pygame.draw.line(surfer_surf, self.color, (center_x, body_start_y + 5), 
                        (right_arm_end_x, right_arm_end_y), 2)
        
        leg_start_y = body_end_y
        pygame.draw.line(surfer_surf, self.color, (center_x, leg_start_y), 
                        (center_x - 5, leg_start_y + 10), 2)
        pygame.draw.line(surfer_surf, self.color, (center_x, leg_start_y), 
                        (center_x + 5, leg_start_y + 10), 2)
        
        if self.is_tricking:
            glow_surf = pygame.Surface((surfer_width + 10, surfer_height + 10), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*COLOR_WHITE, 100), 
                             (surfer_width // 2 + 5, surfer_height // 2 + 5), 
                             surfer_width // 2 + 5)
            screen.blit(glow_surf, (int(self.x) - surfer_width // 2 - 5, int(self.y) - surfer_height // 2 - 5))
        
        rotated_surf = pygame.transform.rotate(surfer_surf, math.degrees(self.angle))
        rotated_rect = rotated_surf.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated_surf, rotated_rect)
        
        font = pygame.font.Font(None, 28)
        text = font.render(str(self.index + 1), True, COLOR_WHITE)
        shadow = font.render(str(self.index + 1), True, COLOR_BLACK)
        shadow_rect = shadow.get_rect(center=(int(self.x) + 2, int(self.y) - 35 + 2))
        text_rect = text.get_rect(center=(int(self.x), int(self.y) - 35))
        screen.blit(shadow, shadow_rect)
        screen.blit(text, text_rect)

class Particle:
    def __init__(self, x, y, color=COLOR_WHITE):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-5, -1)
        self.color = color
        self.life = 1.0
        self.decay = random.uniform(0.01, 0.03)
        self.size = random.uniform(2, 5)
    
    def update(self, dt):
        dt_normalized = dt / 16.67
        self.x += self.vx * dt_normalized
        self.y += self.vy * dt_normalized
        self.vy += 0.3 * dt_normalized
        self.life -= self.decay * dt_normalized
        return self.life > 0
    
    def draw(self, screen):
        alpha = int(255 * self.life)
        size = int(self.size * self.life)
        if size > 0 and alpha > 0:
            particle_surf = pygame.Surface((size * 2 + 2, size * 2 + 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(particle_surf, color_with_alpha, (size + 1, size + 1), size)
            screen.blit(particle_surf, (int(self.x) - size - 1, int(self.y) - size - 1))

class Button:
    def __init__(self, x, y, width, height, text, color=COLOR_TEAL):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = tuple(min(255, c + 40) for c in color)
        self.is_hovered = False
    
    def draw(self, screen, font):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, COLOR_WHITE, self.rect, 3, border_radius=10)
        
        text_surf = font.render(self.text, True, COLOR_WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.is_hovered:
                return True
        return False

class Game:
    def __init__(self):
        self.display_mode = DisplayMode.WINDOWED
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Surfers Paradise")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        self.music_manager = MusicManager()
        self.state = GameState.MAIN_MENU
        self.setup_menu()
        self.reset_game()
    
    def setup_menu(self):
        """Setup menu buttons"""
        center_x = SCREEN_WIDTH // 2
        button_width = 300
        button_height = 60
        
        self.menu_buttons = {
            'play': Button(center_x - button_width // 2, 300, button_width, button_height, "Play Game"),
            'settings': Button(center_x - button_width // 2, 380, button_width, button_height, "Settings"),
            'quit': Button(center_x - button_width // 2, 460, button_width, button_height, "Quit")
        }
        
        self.settings_buttons = {
            'windowed': Button(center_x - button_width // 2, 250, button_width, button_height, "Windowed"),
            'fullscreen': Button(center_x - button_width // 2, 330, button_width, button_height, "Fullscreen"),
            'borderless': Button(center_x - button_width // 2, 410, button_width, button_height, "Borderless"),
            'music_toggle': Button(center_x - button_width // 2, 490, button_width, button_height, "Music: ON"),
            'back': Button(center_x - button_width // 2, 570, button_width, button_height, "Back")
        }
    
    def set_display_mode(self, mode):
        """Change display mode"""
        self.display_mode = mode
        if mode == DisplayMode.WINDOWED:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        elif mode == DisplayMode.FULLSCREEN:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        elif mode == DisplayMode.BORDERLESS:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)
    
    def reset_game(self):
        self.level = 1
        self.score = 0
        self.time_remaining = 60.0
        self.waves = []
        self.surfers = []
        self.particles = []
        self.combo_tricks = []
        self.scored_tricks = set()
        self.combo_count = 0
        self.flash_effect = 0
        self.setup_level()
    
    def setup_level(self):
        num_waves = min(2 + (self.level - 1), 5)
        self.waves = []
        ocean_floor = SCREEN_HEIGHT - 80
        
        for i in range(num_waves):
            if i == 0:
                wave = Wave(i, num_waves, SCREEN_HEIGHT, bottom_y=ocean_floor)
            else:
                wave = Wave(i, num_waves, SCREEN_HEIGHT, bottom_y=self.waves[i-1].base_y)
            self.waves.append(wave)
        
        self.surfers = []
        for i in range(num_waves):
            surfer = Surfer(i, self.waves[i], SCREEN_WIDTH)
            self.surfers.append(surfer)
    
    def get_target_score(self):
        targets = {1: 1000, 2: 2000, 3: 3500, 4: 5000}
        return targets.get(self.level, 5000 + (self.level - 4) * 1500)
    
    def draw_gradient_background(self):
        sky_height = int(SCREEN_HEIGHT * 0.4)
        for y in range(sky_height):
            ratio = y / sky_height if sky_height > 0 else 0
            r = max(0, min(255, int(COLOR_SKY_BLUE[0] * (1 - ratio * 0.2))))
            g = max(0, min(255, int(COLOR_SKY_BLUE[1] * (1 - ratio * 0.2))))
            b = max(0, min(255, int(COLOR_SKY_BLUE[2] * (1 - ratio * 0.2))))
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        ocean_start = sky_height
        ocean_height = int(SCREEN_HEIGHT * 0.5)
        ocean_end = ocean_start + ocean_height
        for y in range(ocean_start, ocean_end):
            ratio = (y - ocean_start) / ocean_height if ocean_height > 0 else 0
            r = max(0, min(255, int(COLOR_TEAL[0] * (1 - ratio * 0.6) + COLOR_OCEAN_BLUE[0] * ratio)))
            g = max(0, min(255, int(COLOR_TEAL[1] * (1 - ratio * 0.6) + COLOR_OCEAN_BLUE[1] * ratio)))
            b = max(0, min(255, int(COLOR_TEAL[2] * (1 - ratio * 0.4) + COLOR_OCEAN_BLUE[2] * ratio)))
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        beach_start = ocean_end
        beach_height = SCREEN_HEIGHT - beach_start
        for y in range(beach_start, SCREEN_HEIGHT):
            ratio = (y - beach_start) / beach_height if beach_height > 0 else 0
            r = max(0, min(255, int(COLOR_SAND[0] * (1 - ratio * 0.3) + COLOR_SAND_DARK[0] * ratio)))
            g = max(0, min(255, int(COLOR_SAND[1] * (1 - ratio * 0.3) + COLOR_SAND_DARK[1] * ratio)))
            b = max(0, min(255, int(COLOR_SAND[2] * (1 - ratio * 0.3) + COLOR_SAND_DARK[2] * ratio)))
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        cloud_y = sky_height // 3
        for i in range(3):
            cloud_x = SCREEN_WIDTH // 4 * (i + 1)
            self._draw_cloud(cloud_x, cloud_y)
    
    def _draw_cloud(self, x, y):
        cloud_color = (255, 255, 255, 150)
        cloud_surf = pygame.Surface((80, 40), pygame.SRCALPHA)
        pygame.draw.circle(cloud_surf, cloud_color, (20, 20), 15)
        pygame.draw.circle(cloud_surf, cloud_color, (35, 15), 18)
        pygame.draw.circle(cloud_surf, cloud_color, (50, 20), 15)
        pygame.draw.circle(cloud_surf, cloud_color, (40, 25), 12)
        self.screen.blit(cloud_surf, (x - 40, y - 20))
    
    def handle_trick(self, surfer_index, current_time):
        if surfer_index < len(self.surfers):
            surfer = self.surfers[surfer_index]
            if surfer.perform_trick(current_time):
                trick_id = (current_time, surfer_index)
                self.combo_tricks.append(trick_id)
                
                for _ in range(15):
                    particle = Particle(surfer.x, surfer.y)
                    self.particles.append(particle)
                
                self.calculate_score(current_time, trick_id)
                return True
        return False
    
    def calculate_score(self, current_time, trick_id):
        if trick_id in self.scored_tricks:
            return
        
        self.combo_tricks = [(t, s) for t, s in self.combo_tricks 
                            if current_time - t <= COMBO_WINDOW]
        
        if not self.combo_tricks:
            return
        
        unique_surfers = len(set(s for _, s in self.combo_tricks))
        self.combo_count = unique_surfers
        multiplier = unique_surfers
        points = BASE_TRICK_SCORE * multiplier
        self.score += points
        self.scored_tricks.add(trick_id)
        
        if multiplier >= 2:
            self.flash_effect = 10
        
        if self.score >= self.get_target_score():
            self.level += 1
            self.setup_level()
            self.time_remaining = 60.0
    
    def update(self, dt):
        current_time = pygame.time.get_ticks()
        
        if self.state == GameState.PLAYING:
            self.time_remaining -= dt / 1000.0
            
            if self.time_remaining <= 0:
                self.state = GameState.GAME_OVER
            
            for wave in self.waves:
                wave.update(dt)
            
            for surfer in self.surfers:
                surfer.update(dt, current_time)
            
            self.particles = [p for p in self.particles if p.update(dt)]
            
            self.combo_tricks = [(t, s) for t, s in self.combo_tricks 
                                if current_time - t <= COMBO_WINDOW]
            self.scored_tricks = {tid for tid in self.scored_tricks 
                                 if tid in self.combo_tricks}
            if not self.combo_tricks:
                self.combo_count = 0
            
            if self.flash_effect > 0:
                self.flash_effect -= 1
    
    def draw(self):
        self.draw_gradient_background()
        
        if self.state == GameState.MAIN_MENU:
            self.draw_main_menu()
        elif self.state == GameState.SETTINGS:
            self.draw_settings()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
    
    def draw_main_menu(self):
        title = self.font_large.render("Surfers Paradise", True, COLOR_WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        shadow = self.font_large.render("Surfers Paradise", True, COLOR_BLACK)
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        subtitle = self.font_small.render("Ride the waves and perform epic tricks!", True, COLOR_WHITE)
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        for button in self.menu_buttons.values():
            button.draw(self.screen, self.font_medium)
    
    def draw_settings(self):
        title = self.font_large.render("Settings", True, COLOR_WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        shadow = self.font_large.render("Settings", True, COLOR_BLACK)
        shadow_rect = shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 103))
        self.screen.blit(shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Update music button text
        music_text = "Music: ON" if self.music_manager.music_enabled else "Music: OFF"
        self.settings_buttons['music_toggle'].text = music_text
        
        # Draw display mode indicator
        mode_text = f"Current: {self.display_mode.name}"
        mode_surf = self.font_small.render(mode_text, True, COLOR_WHITE)
        mode_rect = mode_surf.get_rect(center=(SCREEN_WIDTH // 2, 190))
        self.screen.blit(mode_surf, mode_rect)
        
        for button in self.settings_buttons.values():
            button.draw(self.screen, self.font_medium)
    
    def draw_game(self):
        if self.flash_effect > 0:
            flash_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash_surf.set_alpha(50)
            flash_surf.fill(COLOR_WHITE)
            self.screen.blit(flash_surf, (0, 0))
        
        for wave in self.waves:
            wave.draw(self.screen)
        
        for particle in self.particles:
            particle.draw(self.screen)
        
        for surfer in self.surfers:
            surfer.draw(self.screen)
        
        self.draw_ui()
    
    def draw_ui(self):
        y_offset = 10
        
        score_text = self.font_medium.render(f"Score: {self.score}", True, COLOR_WHITE)
        shadow_score = self.font_medium.render(f"Score: {self.score}", True, COLOR_BLACK)
        self.screen.blit(shadow_score, (13, y_offset + 3))
        self.screen.blit(score_text, (10, y_offset))
        y_offset += 40
        
        target = self.get_target_score()
        target_text = self.font_small.render(f"Target: {target}", True, COLOR_WHITE)
        shadow_target = self.font_small.render(f"Target: {target}", True, COLOR_BLACK)
        self.screen.blit(shadow_target, (13, y_offset + 2))
        self.screen.blit(target_text, (10, y_offset))
        y_offset += 30
        
        if self.combo_count > 1:
            combo_text = self.font_medium.render(f"COMBO x{self.combo_count}!", True, COLOR_ORANGE)
            shadow_combo = self.font_medium.render(f"COMBO x{self.combo_count}!", True, COLOR_BLACK)
            self.screen.blit(shadow_combo, (13, y_offset + 3))
            self.screen.blit(combo_text, (10, y_offset))
            y_offset += 40
        
        time_text = self.font_medium.render(f"Time: {int(self.time_remaining)}s", True, COLOR_WHITE)
        shadow_time = self.font_medium.render(f"Time: {int(self.time_remaining)}s", True, COLOR_BLACK)
        self.screen.blit(shadow_time, (SCREEN_WIDTH - 153, 13))
        self.screen.blit(time_text, (SCREEN_WIDTH - 150, 10))
        
        level_text = self.font_medium.render(f"Level: {self.level}", True, COLOR_WHITE)
        shadow_level = self.font_medium.render(f"Level: {self.level}", True, COLOR_BLACK)
        self.screen.blit(shadow_level, (SCREEN_WIDTH - 153, 53))
        self.screen.blit(level_text, (SCREEN_WIDTH - 150, 50))
        
        controls_text = self.font_small.render("Press 1-5 to perform tricks | ESC for menu", True, COLOR_WHITE)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        shadow_controls = self.font_small.render("Press 1-5 to perform tricks | ESC for menu", True, COLOR_BLACK)
        shadow_controls_rect = shadow_controls.get_rect(center=(SCREEN_WIDTH // 2 + 2, SCREEN_HEIGHT - 28))
        self.screen.blit(shadow_controls, shadow_controls_rect)
        self.screen.blit(controls_text, controls_rect)
    
    def draw_game_over(self):
        self.draw_game()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(COLOR_BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("Game Over", True, COLOR_PINK)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        shadow_go = self.font_large.render("Game Over", True, COLOR_BLACK)
        shadow_go_rect = shadow_go.get_rect(center=(SCREEN_WIDTH // 2 + 3, SCREEN_HEIGHT // 2 - 97))
        self.screen.blit(shadow_go, shadow_go_rect)
        self.screen.blit(game_over_text, game_over_rect)
        
        final_score_text = self.font_medium.render(f"Final Score: {self.score}", True, COLOR_WHITE)
        final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        shadow_fs = self.font_medium.render(f"Final Score: {self.score}", True, COLOR_BLACK)
        shadow_fs_rect = shadow_fs.get_rect(center=(SCREEN_WIDTH // 2 + 2, SCREEN_HEIGHT // 2 - 28))
        self.screen.blit(shadow_fs, shadow_fs_rect)
        self.screen.blit(final_score_text, final_score_rect)
        
        level_text = self.font_medium.render(f"Level Reached: {self.level}", True, COLOR_WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        shadow_lvl = self.font_medium.render(f"Level Reached: {self.level}", True, COLOR_BLACK)
        shadow_lvl_rect = shadow_lvl.get_rect(center=(SCREEN_WIDTH // 2 + 2, SCREEN_HEIGHT // 2 + 22))
        self.screen.blit(shadow_lvl, shadow_lvl_rect)
        self.screen.blit(level_text, level_rect)
        
        restart_text = self.font_small.render("Press R to Restart or ESC for Menu", True, COLOR_WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(restart_text, restart_rect)
    
    def handle_event(self, event):
        if self.state == GameState.MAIN_MENU:
            if self.menu_buttons['play'].handle_event(event):
                self.state = GameState.PLAYING
                self.music_manager.play()
            elif self.menu_buttons['settings'].handle_event(event):
                self.state = GameState.SETTINGS
            elif self.menu_buttons['quit'].handle_event(event):
                return False
        
        elif self.state == GameState.SETTINGS:
            if self.settings_buttons['windowed'].handle_event(event):
                self.set_display_mode(DisplayMode.WINDOWED)
            elif self.settings_buttons['fullscreen'].handle_event(event):
                self.set_display_mode(DisplayMode.FULLSCREEN)
            elif self.settings_buttons['borderless'].handle_event(event):
                self.set_display_mode(DisplayMode.BORDERLESS)
            elif self.settings_buttons['music_toggle'].handle_event(event):
                self.music_manager.toggle()
            elif self.settings_buttons['back'].handle_event(event):
                self.state = GameState.MAIN_MENU
        
        elif self.state == GameState.PLAYING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    self.handle_trick(0, pygame.time.get_ticks())
                elif event.key == pygame.K_2:
                    self.handle_trick(1, pygame.time.get_ticks())
                elif event.key == pygame.K_3:
                    self.handle_trick(2, pygame.time.get_ticks())
                elif event.key == pygame.K_4:
                    self.handle_trick(3, pygame.time.get_ticks())
                elif event.key == pygame.K_5:
                    self.handle_trick(4, pygame.time.get_ticks())
                elif event.key == pygame.K_ESCAPE:
                    self.state = GameState.MAIN_MENU
        
        elif self.state == GameState.GAME_OVER:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.reset_game()
                    self.state = GameState.PLAYING
                elif event.key == pygame.K_ESCAPE:
                    self.state = GameState.MAIN_MENU
        
        if event.type == pygame.QUIT:
            return False
        
        return True
    
    def run(self):
        running = True
        
        while running:
            dt = self.clock.tick(FPS)
            
            for event in pygame.event.get():
                if not self.handle_event(event):
                    running = False
            
            self.update(dt)
            self.draw()
            pygame.display.flip()
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
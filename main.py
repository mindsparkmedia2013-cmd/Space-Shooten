import pygame
import random
import sys
import math

pygame.init()

# Telefon ekranini avtomatik aniqlash
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
if WIDTH < 100 or HEIGHT < 100:
    WIDTH, HEIGHT = 720, 1280

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Solar Space Shooter Pro")

# Ranglar
DARK_BLUE = (10, 10, 30)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
RED = (255, 50, 50)

# Asteroid piksellari uchun ranglar palitrasi
DARK_GRAY = (40, 40, 45)      
MID_GRAY = (80, 80, 85)       
LIGHT_GRAY = (130, 130, 135)   
BLACK = (0, 0, 0)             
TRANS = (0, 0, 1)             

_ = TRANS
B = BLACK
M = MID_GRAY
L = LIGHT_GRAY
D = DARK_GRAY

ASTEROID_TEMPLATE = [
    [_, _, B, B, B, B, _, _],
    [_, B, L, L, M, D, B, _],
    [B, L, L, M, M, D, D, B],
    [B, M, M, M, D, D, D, B],
    [B, M, D, D, D, D, D, B],
    [B, M, M, D, D, D, B, _],
    [_, B, M, M, D, B, _, _],
    [_, _, B, B, B, _, _, _]
]

clock = pygame.time.Clock()

# Yulduzlar ro'yxati
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)] for _ in range(50)]

# --- QUYOSH TIZIMI SAYYORALARI (URAN QO'SHILDI) ---
def draw_earth(surface, x, y, radius):
    pygame.draw.circle(surface, (40, 120, 220), (int(x), int(y)), radius)
    pygame.draw.circle(surface, (50, 160, 80), (int(x) - radius//3, int(y) - radius//4), radius//3)
    pygame.draw.circle(surface, (50, 160, 80), (int(x) + radius//4, int(y) + radius//3), radius//2.5)

def draw_saturn(surface, x, y, radius):
    pygame.draw.circle(surface, (230, 200, 140), (int(x), int(y)), radius)
    ring_rect = pygame.Rect(int(x) - radius * 1.7, int(y) - radius // 4, radius * 3.4, radius // 2)
    pygame.draw.ellipse(surface, (190, 160, 110), ring_rect, 6)

def draw_uran(surface, x, y, radius):
    # Uran: Och ko'k/firuza rangda va o'ziga has tikroq (vertikalroq) halqali sayyora
    pygame.draw.circle(surface, (120, 210, 220), (int(x), int(y)), radius)
    pygame.draw.circle(surface, (90, 170, 180), (int(x) - radius//4, int(y) - radius//4), radius//3)
    # Uranning o'ziga xos qiyshiqroq pikselli halqasi
    ring_rect = pygame.Rect(int(x) - radius * 1.4, int(y) - radius // 2, radius * 2.8, radius)
    pygame.draw.ellipse(surface, (160, 230, 240), ring_rect, 4)

def draw_mars(surface, x, y, radius):
    pygame.draw.circle(surface, (195, 80, 50), (int(x), int(y)), radius)
    pygame.draw.circle(surface, (140, 50, 30), (int(x) - radius//3, int(y) - radius//4), radius//3)

def draw_jupiter(surface, x, y, radius):
    pygame.draw.circle(surface, (215, 175, 130), (int(x), int(y)), radius)
    pygame.draw.rect(surface, (170, 120, 80), (int(x) - radius, int(y) - radius//3, radius * 2, radius//4))
    pygame.draw.circle(surface, (160, 50, 40), (int(x) + radius//3, int(y) + radius//6), radius//5)

def draw_neptune(surface, x, y, radius):
    pygame.draw.circle(surface, (40, 80, 180), (int(x), int(y)), radius)
    pygame.draw.circle(surface, (30, 60, 140), (int(x) + radius//3, int(y) + radius//4), radius//2)

PLANET_TYPES = [
    {"draw": draw_earth, "radius": 55},
    {"draw": draw_saturn, "radius": 50},
    {"draw": draw_uran, "radius": 48}, # Yangi halqali sayyora
    {"draw": draw_mars, "radius": 45},
    {"draw": draw_jupiter, "radius": 85},
    {"draw": draw_neptune, "radius": 60}
]

planets = []

def spawn_planet():
    p_type = random.choice(PLANET_TYPES)
    radius = p_type["radius"]
    x = random.randint(radius + 50, WIDTH - radius - 50)
    y = -radius - 150
    speed = 0.25  # Sayyoralarning o'tishi ancha sekinlashtirildi
    planets.append([x, y, p_type, speed])

# O'yin boshida ekranda birdaniga bir nechta sayyora bo'lishi uchun ularni har xil balandlikda yaratamiz
for i in range(2):
    p_type = random.choice(PLANET_TYPES)
    radius = p_type["radius"]
    x = random.randint(radius + 50, WIDTH - radius - 50)
    y = random.randint(100, HEIGHT - 300)
    planets.append([x, y, p_type, 0.25])

def reset_game():
    global player_x, player_y, target_x, target_y, bullets, asteroids, particles, score, game_over
    player_x, player_y = WIDTH // 2, HEIGHT - 200
    target_x, target_y = WIDTH // 2, HEIGHT - 200
    bullets = []
    asteroids = []
    particles = []
    score = 0
    game_over = False

PLAYER_SPEED = 8
font = pygame.font.Font(None, 60) 
game_over_font = pygame.font.Font(None, 80)
bullet_timer = 0

reset_game()

running = True
while running:
    clock.tick(60)
    screen.fill(DARK_BLUE)
    
    # --- Yulduzlar harakati ---
    for star in stars:
        star[1] += star[2]
        if star[1] > HEIGHT: 
            star[1] = 0
            star[0] = random.randint(0, WIDTH)
        pygame.draw.circle(screen, WHITE, (star[0], int(star[1])), star[2])

    # --- Sayyoralar harakati (Ekranda 2-3 ta sayyora turadi) ---
    if len(planets) < 3 and random.randint(1, 350) == 1:
        spawn_planet()

    for pl in planets[:]:
        pl[1] += pl[3] # Sekin surilish (speed = 0.25)
        x_pos, y_pos, info_p = pl[0], pl[1], pl[2]
        info_p["draw"](screen, x_pos, y_pos, info_p["radius"])
        
        # Pikselli kontrast berish uchun yengil tashqi chiziq
        pygame.draw.circle(screen, (0, 0, 0), (int(x_pos)+3, int(y_pos)+3), info_p["radius"], 3)

        if pl[1] > HEIGHT + info_p["radius"] + 150:
            planets.remove(pl)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and game_over:
            reset_game()

    if not game_over:
        # --- Boshqaruv ---
        if pygame.mouse.get_pressed()[0]:
            target_x, target_y = pygame.mouse.get_pos()

        dx = target_x - player_x
        dy = target_y - player_y
        distance = math.hypot(dx, dy)

        if distance > PLAYER_SPEED:
            player_x += (dx / distance) * PLAYER_SPEED
            player_y += (dy / distance) * PLAYER_SPEED
        else:
            player_x = target_x
            player_y = target_y

        # --- Avtomatik o'q otish ---
        bullet_timer += 1
        if bullet_timer >= 12:
            bullets.append([player_x, player_y - 30])
            bullet_timer = 0

        # --- Asteroidlarni yaratish (GIGANT VA KAM) ---
        if random.randint(1, 110) == 1:
            hp = random.randint(6, 12) 
            p_size = random.randint(14, 20) # Yanada kattaroq, haybatli toshlar
            asteroids.append([random.randint(80, WIDTH-80), -120, p_size, hp, 0])

        # --- O'qlar harakati ---
        for b in bullets[:]:
            b[1] -= 12
            pygame.draw.rect(screen, RED, (b[0]-3, b[1], 6, 20))
            if b[1] < 0: bullets.remove(b)

        player_rect = pygame.Rect(player_x - 30, player_y - 30, 60, 65)

        # --- Asteroidlar va To'qnashuvlar ---
        for ast in asteroids[:]:
            ast[1] += 2.5  
            
            ax, ay, p_size, hp, vib_timer = ast[0], ast[1], ast[2], ast[3], ast[4]
            ast_width = 8 * p_size
            ast_height = 8 * p_size

            if vib_timer > 0:
                ax += random.randint(-6, 6)
                ast[4] -= 1 

            # PIKSEL ART ASTEROIDNI CHIZISH
            for row_idx, row in enumerate(ASTEROID_TEMPLATE):
                for col_idx, color in enumerate(row):
                    if color != TRANS:
                        pixel_x = ax - ast_width // 2 + col_idx * p_size
                        pixel_y = ay - ast_height // 2 + row_idx * p_size
                        pygame.draw.rect(screen, color, (pixel_x, pixel_y, p_size, p_size))

            ast_rect = pygame.Rect(ax - ast_width//2, ay - ast_height//2, ast_width, ast_height)

            if player_rect.colliderect(ast_rect):
                game_over = True
                for _ in range(30):
                    particles.append([player_x, player_y, random.randint(-6, 6), random.randint(-6, 6), 25])
                break

            for b in bullets[:]:
                if ast_rect.collidepoint(b[0], b[1]):
                    if b in bullets: bullets.remove(b)
                    ast[3] -= 1  
                    ast[4] = 8   
                    
                    for _ in range(4):
                        particles.append([b[0], b[1], random.randint(-3, 3), random.randint(1, 4), 8])

                    if ast[3] <= 0: 
                        if ast in asteroids: asteroids.remove(ast)
                        score += 25  
                        for _ in range(20):
                            particles.append([ax, ay, random.randint(-6, 6), random.randint(-6, 6), 22])
                    break
            
            if ast[1] > HEIGHT + 120:
                if ast in asteroids: asteroids.remove(ast)

    # --- Portlash zarrachalari ---
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1
        pygame.draw.circle(screen, MID_GRAY if not game_over else RED, (int(p[0]), int(p[1])), max(1, p[4]//4))
        if p[4] <= 0: particles.remove(p)

    # --- RAKETA CHIZISH ---
    if not game_over:
        pygame.draw.polygon(screen, GOLD, [(player_x, player_y-30), (player_x-30, player_y+20), (player_x+30, player_y+20)])
        pygame.draw.rect(screen, (200, 200, 200), (player_x-10, player_y+20, 20, 15))
        pygame.draw.polygon(screen, RED, [(player_x-8, player_y+35), (player_x+8, player_y+35), (player_x, player_y+50 + random.randint(-8, 8))])

    # --- BALL PANELI ---
    score_text = font.render(f"BALL: {score}", True, WHITE)
    screen.blit(score_text, (20, 30))

    if game_over:
        go_text = game_over_font.render("GAME OVER", True, RED)
        restart_text = font.render("Qayta boshlash uchun bosing", True, WHITE)
        screen.blit(go_text, (WIDTH // 2 - go_text.get_width() // 2, HEIGHT // 2 - 100))
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 10))

    pygame.display.flip()

pygame.quit()
sys.exit()

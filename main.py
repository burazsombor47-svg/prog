# main_pygbag_friendly.py
# Modified from user's main.py for Pygbag (remove asyncio, enable SCALED/resizable)

import pygame
import sys
import random
import math
import traceback

pygame.init()
pygame.font.init()

# keep your original sizes but allow scaling in the browser
WIDTH = 1920
HEIGHT = 1080
FPS = 60

GRAVITY = 1
JUMP_POWER = -40
SCROLL_SPEED = 8.6
JUMP_ANGLE = 30

FLOOR_Y = 820
BG_COLOR = (14, 11, 7)

# Use SCALED so pygbag/browser can scale the surface to the canvas
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE)
pygame.display.set_caption("Barlang Geod")
clock = pygame.time.Clock()

font_title = pygame.font.SysFont("Arial", 110, bold=True)
font_large = pygame.font.SysFont("Arial", 70)
font_medium = pygame.font.SysFont("Arial", 48)
font_small = pygame.font.SysFont("Arial", 32)

def create_rock_texture(w, h, base, dark):
    surf = pygame.Surface((w, h))
    # lock for performance
    surf.lock()
    for x in range(w):
        for y in range(h):
            n = (math.sin(x * 0.02 + y * 0.03) * 0.35 +
                 math.sin(x * 0.06 + y * 0.08) * 0.25 +
                 random.random() * 0.18) * 0.5 + 0.5
            grad = y / h * 0.35
            r = int(base[0] * (0.78 + n * 0.38 - grad * 0.25))
            g = int(base[1] * (0.78 + n * 0.33 - grad * 0.28))
            b = int(base[2] * (0.78 + n * 0.29 - grad * 0.32))
            r = max(55, min(155, r))
            g = max(45, min(135, g))
            b = max(35, min(115, b))
            surf.set_at((x, y), (r, g, b))
    surf.unlock()
    return surf

rock_tex = create_rock_texture(160, 160, (118, 108, 88), (82, 72, 58))
floor_tex = create_rock_texture(90, 90, (78, 68, 53), (58, 51, 41))
ceiling_tex = create_rock_texture(90, 90, (52, 42, 32), (38, 31, 25))

class Player:
    def __init__(self):
        self.w = 92
        self.h = 135
        self.base_x = 340
        self.x = self.base_x
        self.y = FLOOR_Y - self.h
        self.vy = 0
        self.vx = 0
        self.on_ground = True
        self.anim = 0

    def update(self):
        self.vy += GRAVITY
        self.y += self.vy
        self.anim += 0.19

        if not self.on_ground:
            self.x += self.vx
            self.vx *= 0.965
        else:
            self.x = self.base_x
            self.vx = 0

        if self.y >= FLOOR_Y - self.h:
            self.y = FLOOR_Y - self.h
            self.vy = 0
            self.on_ground = True

        if self.y < 75:
            self.y = 75
            self.vy = 0

        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def jump(self):
        if self.on_ground:
            angle = math.radians(55)
            power = 43.5
            self.vx = power * math.cos(angle) * 0.92
            self.vy = -power * math.sin(angle)
            self.on_ground = False

    def draw(self, surf):
        sh = pygame.Surface((self.w + 34, 26), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0,0,0,75), (0,0,self.w+34,26))
        surf.blit(sh, (self.x-17, FLOOR_Y+9))

        pygame.draw.ellipse(surf, (68,68,68), (self.x+6, self.y+3, self.w-14, 46))
        pygame.draw.ellipse(surf, (95,95,95), (self.x+11, self.y+7, self.w-26, 18))
        pygame.draw.circle(surf, (255,225,95), (self.x+55, self.y+23), 19)
        pygame.draw.circle(surf, (255,255,255), (self.x+58, self.y+19), 6)

        pygame.draw.circle(surf, (245,208,178), (self.x+46, self.y+37), 29)
        pygame.draw.circle(surf, (210,170,140), (self.x+37, self.y+48), 7)
        pygame.draw.circle(surf, (28,28,28), (self.x+61, self.y+33), 7)
        pygame.draw.circle(surf, (255,255,255), (self.x+63, self.y+31), 3)
        pygame.draw.arc(surf, (180,140,110), (self.x+36, self.y+47, 20, 8), 0.2, 2.8, 3)

        pygame.draw.rect(surf, (26,26,98), (self.x+15, self.y+57, self.w-31, 54))
        pygame.draw.line(surf, (15,15,70), (self.x+19, self.y+62), (self.x+19, self.y+105), 4)
        pygame.draw.rect(surf, (210,155,55), (self.x+19, self.y+91, self.w-38, 15))
        pygame.draw.rect(surf, (15,15,70), (self.x+24, self.y+67, 19, 18))
        pygame.draw.circle(surf, (200,170,70), (self.x+52, self.y+95), 9)

        off = math.sin(self.anim * 6.5) * 7.5
        pygame.draw.rect(surf, (20,18,14), (self.x+21, self.y+101, 25, 34))
        pygame.draw.rect(surf, (20,18,14), (self.x+45+off, self.y+101, 25, 34))
        pygame.draw.ellipse(surf, (10,8,7), (self.x+19, self.y+130, 29, 13))
        pygame.draw.ellipse(surf, (10,8,7), (self.x+44+off, self.y+130, 29, 13))
        pygame.draw.line(surf, (40,35,30), (self.x+23, self.y+130), (self.x+42, self.y+130), 3)

        a = math.sin(self.anim * 4) * 8 if not self.on_ground else 0
        pygame.draw.line(surf, (210,175,145), (self.x+62, self.y+64), (self.x+78, self.y+74), 13)
        pygame.draw.line(surf, (210,175,145), (self.x+78, self.y+74), (self.x+105+a, self.y+88), 11)
        pygame.draw.line(surf, (165,125,75), (self.x+102+a, self.y+86), (self.x+135+a*1.2, self.y+104), 15)
        pygame.draw.polygon(surf, (225,185,105), [
            (self.x+128+a*1.2, self.y+98),
            (self.x+155+a*1.2, self.y+93),
            (self.x+145+a*1.2, self.y+115)
        ])

class Obstacle:
    def __init__(self, wx):
        self.wx = wx
        self.w = random.randint(100, 140)
        self.type = random.choice(['bottom', 'bottom', 'both', 'top'])
        if self.type == 'bottom':
            self.h = random.randint(220, 380)
        elif self.type == 'top':
            self.h = random.randint(200, 360)
        else:
            self.hb = random.randint(210, 370)
            self.ht = random.randint(190, 350)

    def sx(self, cam):
        return self.wx - cam

    def get_hit_rect(self, cam):
        x = self.sx(cam)
        center_x = x + self.w // 2
        hit_x = center_x - 46
        hit_w = 92

        if self.type == 'bottom':
            return pygame.Rect(hit_x, FLOOR_Y - self.h + 30, hit_w, self.h - 30)
        elif self.type == 'top':
            return pygame.Rect(hit_x, 30, hit_w, self.h - 30)
        elif self.type == 'both':
            return [
                pygame.Rect(hit_x, FLOOR_Y - self.hb + 30, hit_w, self.hb - 30),
                pygame.Rect(hit_x, 30, hit_w, self.ht - 30)
            ]
        return None

    def draw(self, surf, cam):
        x = self.sx(cam)
        if x + self.w < -30 or x > WIDTH + 30:
            return

        if self.type in ['bottom', 'both']:
            h = self.hb if self.type == 'both' else self.h
            pygame.draw.rect(surf, (90,80,70), (x+10, FLOOR_Y - h + 20, self.w-20, h-20))
            pygame.draw.rect(surf, (110,100,85), (x+15, FLOOR_Y - h + 30, self.w-30, h-40))

        if self.type in ['top', 'both']:
            h = self.ht if self.type == 'both' else self.h
            pygame.draw.rect(surf, (90,80,70), (x+10, 20, self.w-20, h-20))
            pygame.draw.rect(surf, (110,100,85), (x+15, 30, self.w-30, h-40))

# game state and helpers
player = Player()
obstacles = []
cam_x = 0
dist = 0
best = 0
state = "menu"
last_ob = -950

def reset():
    global player, obstacles, cam_x, dist, last_ob
    player = Player()
    obstacles = []
    cam_x = 0
    dist = 0
    last_ob = -950

def add_obstacle():
    global last_ob
    x = cam_x + WIDTH + random.randint(140, 380)
    obstacles.append(Obstacle(x))
    last_ob = x

def main():
    global cam_x, dist, state, best, last_ob
    running = True
    try:
        while running:
            clock.tick(FPS)
            screen.fill(BG_COLOR)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if state == "menu":
                            reset()
                            state = "playing"
                            add_obstacle()
                        elif state == "playing":
                            player.jump()
                        elif state == "gameover":
                            state = "menu"

            if state == "playing":
                player.update()
                cam_x += SCROLL_SPEED
                dist = int(cam_x / 5.2)

                if cam_x - last_ob > 620:
                    add_obstacle()

                collided = False
                for ob in obstacles[:]:
                    hit_rect = ob.get_hit_rect(cam_x)
                    if hit_rect:
                        if isinstance(hit_rect, list):
                            for r in hit_rect:
                                if player.rect.colliderect(r):
                                    collided = True
                                    break
                        else:
                            if player.rect.colliderect(hit_rect):
                                collided = True

                    if collided:
                        break

                    ob.draw(screen, cam_x)
                    if ob.sx(cam_x) < -220:
                        obstacles.remove(ob)

                if collided:
                    if dist > best:
                        best = dist
                    state = "gameover"

                tile = 90
                off_floor = int(cam_x * 0.4) % tile
                off_ceil = int(cam_x * 0.25) % tile
                for xx in range(-tile, WIDTH + tile, tile):
                    screen.blit(pygame.transform.scale(floor_tex, (tile, HEIGHT - FLOOR_Y)), (xx - off_floor, FLOOR_Y))
                    screen.blit(pygame.transform.scale(ceiling_tex, (tile, 180)), (xx - off_ceil, 0))

                player.draw(screen)

                t = font_medium.render(f"TÁVOLSÁG: {dist} m", True, (255,245,190))
                screen.blit(t, (60, 35))

            elif state == "menu":
                for xx in range(0, WIDTH + 90, 90):
                    screen.blit(pygame.transform.scale(floor_tex, (90, 200)), (xx, FLOOR_Y - 40))
                    screen.blit(pygame.transform.scale(ceiling_tex, (90, 220)), (xx, 0))

                screen.blit(font_title.render("BARLANG GEOD", True, (235,195,95)), (WIDTH//2 - 280, 140))
                screen.blit(font_large.render("Végtelen bánya kaland", True, (205,175,105)), (WIDTH//2 - 280, 280))
                screen.blit(font_medium.render("Ugrás: SPACE", True, (255,255,255)), (WIDTH//2 - 140, 460))
                screen.blit(font_small.render("Nyomd meg a SPACE billentyűt a kezdéshez", True, (235,235,235)), (WIDTH//2 - 280, 540))

                d = Player()
                d.x = WIDTH // 2 - 46
                d.y = FLOOR_Y - d.h - 30
                d.draw(screen)

            elif state == "gameover":
                for xx in range(0, WIDTH + 90, 90):
                    screen.blit(pygame.transform.scale(floor_tex, (90, HEIGHT - FLOOR_Y)), (xx, FLOOR_Y))
                    screen.blit(pygame.transform.scale(ceiling_tex, (90, 180)), (xx, 0))

                screen.blit(font_title.render("JÁTÉK VÉGE", True, (215,70,70)), (WIDTH//2 - 240, 210))
                screen.blit(font_large.render(f"Távolság: {dist} m", True, (255,255,255)), (WIDTH//2 - 220, 350))
                screen.blit(font_medium.render(f"Legjobb: {best} m", True, (255,235,120)), (WIDTH//2 - 160, 450))
                screen.blit(font_small.render("SPACE – vissza a főmenübe", True, (225,225,225)), (WIDTH//2 - 220, 620))

            pygame.display.flip()

    except Exception:
        # print stacktrace to browser console so you can inspect errors in DevTools
        traceback.print_exc()

if __name__ == "__main__":
    main()
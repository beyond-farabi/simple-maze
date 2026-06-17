
import os
import pygame
from settings import *


# ===========================================================================
# 1. GRAFIK PROSEDURAL
# ===========================================================================
def _try_load(name, size):
    if not ASSET_PATH:
        return None
    path = os.path.join(ASSET_PATH, name)
    if not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, (size, size))
    except pygame.error:
        return None


def make_hero_surface(size):
    # Pac-Man kuning menghadap ke kanan (mulut terbuka).
    img = _try_load("hero.png", size)
    if img:
        return img
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    r = size // 2
    pygame.draw.circle(surf, COL_HERO, (r, r), r)
    # Mulut: irisan gelap menghadap ke kanan
    pygame.draw.polygon(
        surf, COL_BG,
        [(r, r), (size, int(r * 0.40)), (size, int(r * 1.60))]
    )
    # Mata
    pygame.draw.circle(surf, (30, 30, 40),
                       (int(r * 0.85), int(r * 0.5)), max(2, size // 12))
    return surf


def make_enemy_surface(size):
    # Musuh 'cyborg': kotak membulat merah dengan dua mata.
    img = _try_load("cyborg.png", size)
    if img:
        return img
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    body = pygame.Rect(2, 2, size - 4, size - 4)
    pygame.draw.rect(surf, COL_ENEMY, body, border_radius=size // 5)
    pygame.draw.rect(surf, (255, 150, 150), body, width=2,
                     border_radius=size // 5)
    eye_r = max(2, size // 9)
    ey = int(size * 0.42)
    pygame.draw.circle(surf, COL_ENEMY_EYE, (int(size * 0.34), ey), eye_r)
    pygame.draw.circle(surf, COL_ENEMY_EYE, (int(size * 0.66), ey), eye_r)
    pygame.draw.circle(surf, (40, 0, 0), (int(size * 0.34), ey), eye_r // 2)
    pygame.draw.circle(surf, (40, 0, 0), (int(size * 0.66), ey), eye_r // 2)
    return surf


def make_goal_surface(size):
    # Portal tujuan: lingkaran konsentris hijau.
    img = _try_load("goal.png", size)
    if img:
        return img
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    r = size // 2
    pygame.draw.circle(surf, COL_GOAL, (r, r), r)
    pygame.draw.circle(surf, COL_BG, (r, r), int(r * 0.66))
    pygame.draw.circle(surf, COL_GOAL, (r, r), int(r * 0.36))
    return surf


def make_bullet_surface(size):
    # Peluru kecil bercahaya.
    img = _try_load("bullet.png", size)
    if img:
        return img
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    r = size // 2
    pygame.draw.circle(surf, COL_BULLET, (r, r), r)
    pygame.draw.circle(surf, (255, 255, 220), (r, r), max(1, r // 2))
    return surf


# ===========================================================================
# 2. KELAS-KELAS SPRITE
# ===========================================================================
class GameSprite(pygame.sprite.Sprite):
    # Kelas induk untuk semua sprite: menyimpan image dan rect.
    def __init__(self, surface, x, y):
        super().__init__()
        self.image = surface
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def reset(self, window):
        # Gambar sprite ke jendela pada posisinya sekarang.
        window.blit(self.image, self.rect.topleft)


class Player(GameSprite):
    # Pemain utama: bergerak dengan WASD dan menembak ke arah hadap.

    def __init__(self, x, y):
        self._base = make_hero_surface(HERO_SIZE)   # citra dasar (hadap kanan)
        super().__init__(self._base, x, y)
        self.facing = (1, 0)        # arah hadap terakhir (dx, dy)
        self._last_fire = 0         # waktu tembakan terakhir (ms)

    def _apply_facing_rotation(self):
        # Putar citra Pac-Man agar mulutnya menghadap arah gerak.
        dx, dy = self.facing
        angle = 0
        if   dx > 0: angle = 0
        elif dx < 0: angle = 180
        elif dy < 0: angle = 90
        elif dy > 0: angle = -90
        center = self.rect.center
        self.image = pygame.transform.rotate(self._base, angle)
        self.rect = self.image.get_rect(center=center)

    def update(self, walls, bounds):
        # Baca papan ketik, lalu gerak dengan tabrakan per-sumbu.
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_a]: dx -= HERO_SPEED
        if keys[pygame.K_d]: dx += HERO_SPEED
        if keys[pygame.K_w]: dy -= HERO_SPEED
        if keys[pygame.K_s]: dy += HERO_SPEED

        # Perbarui arah hadap (utamakan sumbu yang aktif)
        if dx != 0:
            self.facing = (1 if dx > 0 else -1, 0)
        elif dy != 0:
            self.facing = (0, 1 if dy > 0 else -1)

        # --- Gerak sumbu-X lalu selesaikan tabrakan horizontal ---
        self.rect.x += dx
        self.rect.clamp_ip(bounds)
        for w in walls:
            if self.rect.colliderect(w):
                if dx > 0:
                    self.rect.right = w.left
                elif dx < 0:
                    self.rect.left = w.right

        # gerak sumbu-Y lalu selesaikan tabrakan vertikal
        self.rect.y += dy
        self.rect.clamp_ip(bounds)
        for w in walls:
            if self.rect.colliderect(w):
                if dy > 0:
                    self.rect.bottom = w.top
                elif dy < 0:
                    self.rect.top = w.bottom

        self._apply_facing_rotation()

    def fire(self, bullets_group):
        # Buat peluru ke arah hadap, dengan jeda (cooldown).
        now = pygame.time.get_ticks()
        if now - self._last_fire < FIRE_COOLDOWN:
            return
        self._last_fire = now
        vx = self.facing[0] * BULLET_SPEED
        vy = self.facing[1] * BULLET_SPEED
        bullets_group.add(Bullet(self.rect.centerx, self.rect.centery, vx, vy))


class Enemy(GameSprite):
    # Musuh patroli pada satu sumbu; memantul di dinding & tepi layar.

    def __init__(self, x, y, speed, axis="x"):
        super().__init__(make_enemy_surface(ENEMY_SIZE), x, y)
        self.speed = speed
        self.axis = axis          # "x" = horizontal, "y" = vertikal
        self.direction = 1        # 1 atau -1

    def update(self, walls, bounds):
        if self.axis == "x":
            self.rect.x += self.speed * self.direction
            hit = any(self.rect.colliderect(w) for w in walls)
            if hit or self.rect.left < bounds.left or self.rect.right > bounds.right:
                self.rect.x -= self.speed * self.direction   # batalkan langkah
                self.direction *= -1                          # balik arah
        else:
            self.rect.y += self.speed * self.direction
            hit = any(self.rect.colliderect(w) for w in walls)
            if hit or self.rect.top < bounds.top or self.rect.bottom > bounds.bottom:
                self.rect.y -= self.speed * self.direction
                self.direction *= -1


class Bullet(GameSprite):
    # Peluru yang melaju ke arah (vx, vy); hilang saat kena dinding/tepi.

    def __init__(self, x, y, vx, vy):
        surf = make_bullet_surface(BULLET_SIZE)
        super().__init__(surf, x - BULLET_SIZE // 2, y - BULLET_SIZE // 2)
        self.vx = vx
        self.vy = vy

    def update(self, walls, bounds):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if not bounds.colliderect(self.rect):
            self.kill()
            return
        for w in walls:
            if self.rect.colliderect(w):
                self.kill()
                return

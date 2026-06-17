import pygame
from random import randint
from settings import *
from sprites import GameSprite, Player, Enemy, Bullet, make_goal_surface

class Game:
    # Status permainan
    PLAYING = "playing"
    WON     = "won"
    LOST    = "lost"

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Maze Game v2")
        self.window = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_big   = pygame.font.Font(None, 72)
        self.font_mid   = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 26)
        # Area bermain (di bawah HUD)
        self.bounds = pygame.Rect(0, HUD_HEIGHT, WIN_WIDTH, WIN_HEIGHT - HUD_HEIGHT)
        self.reset()

    # Penyiapan / penyiapan ulang ronde 
    def reset(self):
        self.state = self.PLAYING
        self.score = 0
        self.start_ticks = pygame.time.get_ticks()
        self.elapsed = 0.0

        # Dinding labirin dari settings.WALL_DEFS
        self.walls = [pygame.Rect(*d) for d in WALL_DEFS]

        # Pemain mulai di kiri-bawah
        self.player = Player(20, WIN_HEIGHT - HERO_SIZE - 24)

        # Portal tujuan di kanan-bawah
        self.goal = GameSprite(
            make_goal_surface(GOAL_SIZE),
            WIN_WIDTH - GOAL_SIZE - 24,
            WIN_HEIGHT - GOAL_SIZE - 24,
        )

        # Grup peluru
        self.bullets = pygame.sprite.Group()

        # Musuh: campuran patroli horizontal & vertikal
        self.enemies = pygame.sprite.Group()
        self.enemies.add(Enemy(620, 170, randint(3, 5), axis="x"))
        self.enemies.add(Enemy(620, 250, randint(3, 5), axis="x"))
        self.enemies.add(Enemy(250, 170, randint(3, 5), axis="x"))
        self.enemies.add(Enemy(450, 300, randint(3, 5), axis="y"))
        self.enemies.add(Enemy(870, 300, randint(3, 5), axis="y"))
        self.enemies.add(Enemy(250, 520, randint(3, 5), axis="x"))

    # Penanganan event 
    def handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return False
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    return False
                if e.key == pygame.K_SPACE and self.state == self.PLAYING:
                    self.player.fire(self.bullets)
                if e.key == pygame.K_r and self.state != self.PLAYING:
                    self.reset()
        return True

    # Pembaruan logika
    def update(self):
        if self.state != self.PLAYING:
            return

        self.elapsed = (pygame.time.get_ticks() - self.start_ticks) / 1000.0

        self.player.update(self.walls, self.bounds)
        self.enemies.update(self.walls, self.bounds)
        self.bullets.update(self.walls, self.bounds)

        # Peluru mengenai musuh -> keduanya hancur, skor bertambah
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True)
        self.score += len(hits)

        # Pemain tersentuh musuh -> kalah
        if pygame.sprite.spritecollide(self.player, self.enemies, False):
            self.state = self.LOST

        # Pemain mencapai portal -> menang
        if self.player.rect.colliderect(self.goal.rect):
            self.state = self.WON

    # Penggambaran
    def _draw_walls(self):
        for w in self.walls:
            pygame.draw.rect(self.window, COL_WALL, w, border_radius=6)
            pygame.draw.rect(self.window, COL_WALL_EDGE, w, width=2, border_radius=6)

    def _draw_hud(self):
        pygame.draw.rect(self.window, COL_HUD_BG, (0, 0, WIN_WIDTH, HUD_HEIGHT))
        skor  = self.font_mid.render(f"Skor: {self.score}", True, COL_TEXT)
        waktu = self.font_mid.render(f"Waktu: {self.elapsed:4.1f}s", True, COL_TEXT)
        bantuan = self.font_small.render(
            "W A S D = gerak   SPASI = tembak   R = ulang   ESC = keluar",
            True, COL_TEXT_DIM)
        self.window.blit(skor, (20, 14))
        self.window.blit(waktu, (210, 14))
        self.window.blit(bantuan, (440, 18))

    def _draw_center_text(self, judul, warna, subjudul):
        overlay = pygame.Surface((WIN_WIDTH, WIN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.window.blit(overlay, (0, 0))
        t1 = self.font_big.render(judul, True, warna)
        t2 = self.font_mid.render(subjudul, True, COL_TEXT)
        self.window.blit(t1, t1.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 - 30)))
        self.window.blit(t2, t2.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 + 40)))

    def draw(self):
        self.window.fill(COL_BG)
        self._draw_walls()
        self.goal.reset(self.window)
        self.bullets.draw(self.window)
        self.enemies.draw(self.window)
        self.player.reset(self.window)
        self._draw_hud()

        if self.state == self.WON:
            self._draw_center_text(
                "MENANG!", COL_WIN,
                f"Skor {self.score} | Waktu {self.elapsed:.1f}s  —  tekan R untuk ulang")
        elif self.state == self.LOST:
            self._draw_center_text(
                "GAME OVER", COL_LOSE,
                "Kamu tertangkap musuh  —  tekan R untuk ulang")

        pygame.display.update()

    # Loop utama
    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            running = self.handle_events()
            self.update()
            self.draw()
        pygame.quit()

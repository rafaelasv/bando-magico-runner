import pygame
import sys
import random
import math

pygame.init()

LARGURA = 800
ALTURA = 400
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Bando Mágico Runner")

AZUL_CEU     = (161, 221, 255)
AZUL_ESCURO  = (70, 130, 180)
VERDE_CHAO   = (110, 200, 110)
VERDE_ESCURO = (34, 139, 34)
VERDE_MEDIO  = (60, 160, 60)
MARROM       = (139, 90, 43)
PRETO        = (20, 20, 20)
VERMELHO     = (220, 60, 60)
BRANCO       = (255, 255, 255)
AMARELO      = (255, 220, 50)
CINZA_CLARO  = (220, 220, 220)

clock = pygame.time.Clock()

fonte         = pygame.font.SysFont("Courier New", 26, bold=True)
fonte_grande  = pygame.font.SysFont("Courier New", 48, bold=True)
fonte_titulo  = pygame.font.SysFont("Courier New", 42, bold=True)
fonte_pequena = pygame.font.SysFont("Courier New", 18, bold=True)

calopsita_img = pygame.image.load("assets/images/calopsita.png").convert_alpha()
calopsita_img = pygame.transform.scale(calopsita_img, (72, 72))

CHAO_Y = 300

MENU      = "menu"
JOGANDO   = "jogando"
GAME_OVER = "game_over"
estado = MENU

tempo_global = 0

# ── NUVENS ───────────────────────────────────────────────────
class Nuvem:
    def __init__(self, x=None):
        self.x = x if x else random.randint(0, LARGURA)
        self.y = random.randint(30, 160)
        self.velocidade = random.uniform(0.4, 1.0)
        self.tamanho = random.choice([1, 1, 2])

    def atualizar(self):
        self.x -= self.velocidade
        if self.x < -120:
            self.x = LARGURA + 20
            self.y = random.randint(30, 160)

    def desenhar(self, superficie):
        p = 8 * self.tamanho
        x, y = int(self.x), int(self.y)
        blocos = [
            (1,1),(2,1),(3,1),
            (0,0),(1,0),(2,0),(3,0),(4,0),
            (1,-1),(2,-1),(3,-1),
        ]
        for (cx, cy) in blocos:
            pygame.draw.rect(superficie, BRANCO,      (x + cx*p, y + cy*p, p, p))
            pygame.draw.rect(superficie, CINZA_CLARO, (x + cx*p, y + cy*p, p, p), 1)


# ── CHÃO ─────────────────────────────────────────────────────
def desenhar_chao():
    pygame.draw.rect(tela, VERDE_CHAO,  (0, CHAO_Y + 48, LARGURA, ALTURA))
    pygame.draw.rect(tela, VERDE_MEDIO, (0, CHAO_Y + 48, LARGURA, 8))
    for gx in range(0, LARGURA, 16):
        pygame.draw.rect(tela, VERDE_ESCURO, (gx,     CHAO_Y + 44, 6, 8))
        pygame.draw.rect(tela, VERDE_ESCURO, (gx + 8, CHAO_Y + 46, 6, 6))


# ── CALOPSITA ────────────────────────────────────────────────
class Calopsita:
    def __init__(self):
        self.x = 120
        self.y = CHAO_Y
        self.velocidade_y = 0
        self.no_chao = True
        self.contador = 0

    def resetar(self):
        self.y = CHAO_Y
        self.velocidade_y = 0
        self.no_chao = True
        self.contador = 0

    def pular(self):
        if self.no_chao:
            self.velocidade_y = -16
            self.no_chao = False

    def atualizar(self):
        self.velocidade_y += 0.8
        self.y += self.velocidade_y
        if self.y >= CHAO_Y:
            self.y = CHAO_Y
            self.velocidade_y = 0
            self.no_chao = True

        if self.no_chao:
            self.contador += 1
        else:
            self.contador = 0

    def desenhar(self, superficie):
        bobbing = int(math.sin(self.contador * 0.3) * 4) if self.no_chao else 0
        superficie.blit(calopsita_img, (self.x, self.y + bobbing))

    def get_rect(self):
        return pygame.Rect(self.x + 8, self.y + 8, 56, 56)


# ── OBSTÁCULO ────────────────────────────────────────────────
class Obstaculo:
    def __init__(self, velocidade):
        self.largura = 24
        self.altura = random.choice([40, 56, 72])
        self.x = LARGURA + 10
        self.y = CHAO_Y + 48 - self.altura
        self.velocidade = velocidade

    def atualizar(self):
        self.x -= self.velocidade

    def fora_da_tela(self):
        return self.x + self.largura < 0

    def desenhar(self, superficie):
        pygame.draw.rect(superficie, MARROM,       (self.x,     self.y,      self.largura,      self.altura))
        pygame.draw.rect(superficie, VERDE_ESCURO, (self.x - 8, self.y - 20, self.largura + 16, 24))
        pygame.draw.rect(superficie, VERDE_ESCURO, (self.x - 4, self.y - 36, self.largura + 8,  20))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.largura, self.altura)


# ── UTILITÁRIOS ──────────────────────────────────────────────
def texto_sombra(superficie, txt, fonte, cor, sombra, cx, cy, centralizado=True):
    s = fonte.render(txt, True, sombra)
    t = fonte.render(txt, True, cor)
    ox = cx - t.get_width() // 2 if centralizado else cx
    superficie.blit(s, (ox + 2, cy + 2))
    superficie.blit(t, (ox, cy))

def desenhar_caixa(x, y, w, h, cor_fundo, cor_borda):
    pygame.draw.rect(tela, cor_fundo, (x, y, w, h))
    pygame.draw.rect(tela, cor_borda, (x, y, w, h), 3)
    for dx, dy in [(0,0),(w-4,0),(0,h-4),(w-4,h-4)]:
        pygame.draw.rect(tela, cor_borda, (x+dx, y+dy, 4, 4))


# ── TELAS ────────────────────────────────────────────────────
def desenhar_menu(tempo):
    tela.fill(AZUL_CEU)
    for n in nuvens:
        n.desenhar(tela)
    desenhar_chao()

    flutuar = int(math.sin(tempo * 0.05) * 6)
    tela.blit(calopsita_img, (LARGURA // 2 - 36, 58 + flutuar))

    texto_sombra(tela, "Bando Magico", fonte_titulo, AMARELO, MARROM, LARGURA//2, 145)
    texto_sombra(tela, "Runner",       fonte_titulo, AMARELO, MARROM, LARGURA//2, 188)

    desenhar_caixa(220, 240, 360, 110, BRANCO, AZUL_ESCURO)
    texto_sombra(tela, "[ CONTROLES ]",     fonte_pequena, AZUL_ESCURO, CINZA_CLARO, LARGURA//2, 250)
    texto_sombra(tela, "ESPACO  ->  Pular", fonte_pequena, PRETO,       CINZA_CLARO, LARGURA//2, 275)
    texto_sombra(tela, "ESC     ->  Sair",  fonte_pequena, PRETO,       CINZA_CLARO, LARGURA//2, 298)

    if (tempo // 30) % 2 == 0:
        texto_sombra(tela, ">> ESPACO para jogar <<", fonte_pequena, VERMELHO, MARROM, LARGURA//2, 362)

def desenhar_hud(score, melhor_score):
    texto_sombra(tela, f"Score: {score}",        fonte, BRANCO,  PRETO, 20,            16, centralizado=False)
    texto_sombra(tela, f"Melhor: {melhor_score}", fonte, AMARELO, PRETO, LARGURA - 210, 16, centralizado=False)

def desenhar_game_over(score, melhor_score):
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    tela.blit(overlay, (0, 0))

    desenhar_caixa(180, 90, 440, 210, (30, 30, 60), VERMELHO)
    texto_sombra(tela, "GAME  OVER",             fonte_grande,  VERMELHO,    PRETO, LARGURA//2, 105)
    texto_sombra(tela, f"Score:  {score}",        fonte,         BRANCO,      PRETO, LARGURA//2, 175)
    texto_sombra(tela, f"Melhor: {melhor_score}",  fonte,         AMARELO,     PRETO, LARGURA//2, 210)
    texto_sombra(tela, "ESPACO -> jogar de novo", fonte_pequena, BRANCO,      PRETO, LARGURA//2, 258)
    texto_sombra(tela, "ESC    -> menu",          fonte_pequena, CINZA_CLARO, PRETO, LARGURA//2, 280)


# ── RESET ────────────────────────────────────────────────────
def resetar_jogo():
    global obstaculos, score, velocidade_jogo, tempo_proximo_obstaculo
    calopsita.resetar()
    obstaculos = []
    score = 0
    velocidade_jogo = 5
    tempo_proximo_obstaculo = 90

calopsita    = Calopsita()
melhor_score = 0
nuvens       = [Nuvem() for _ in range(6)]
resetar_jogo()

# ── LOOP PRINCIPAL ───────────────────────────────────────────
while True:
    tempo_global += 1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if estado in (JOGANDO, GAME_OVER):
                    estado = MENU
                    resetar_jogo()
                else:
                    pygame.quit()
                    sys.exit()

            if event.key == pygame.K_SPACE:
                if estado == MENU:
                    estado = JOGANDO
                    resetar_jogo()
                elif estado == JOGANDO:
                    calopsita.pular()
                elif estado == GAME_OVER:
                    estado = JOGANDO
                    resetar_jogo()

    for n in nuvens:
        n.atualizar()

    if estado == JOGANDO:
        calopsita.atualizar()

        score += 1
        if score % 300 == 0:
            velocidade_jogo += 0.5

        tempo_proximo_obstaculo -= 1
        if tempo_proximo_obstaculo <= 0:
            obstaculos.append(Obstaculo(velocidade_jogo))
            tempo_proximo_obstaculo = random.randint(60, 120)

        for obs in obstaculos:
            obs.atualizar()
        obstaculos = [obs for obs in obstaculos if not obs.fora_da_tela()]

        for obs in obstaculos:
            if calopsita.get_rect().colliderect(obs.get_rect()):
                if score > melhor_score:
                    melhor_score = score
                estado = GAME_OVER

    if estado == MENU:
        desenhar_menu(tempo_global)
    else:
        tela.fill(AZUL_CEU)
        for n in nuvens:
            n.desenhar(tela)
        desenhar_chao()
        for obs in obstaculos:
            obs.desenhar(tela)
        calopsita.desenhar(tela)
        desenhar_hud(score, melhor_score)
        if estado == GAME_OVER:
            desenhar_game_over(score, melhor_score)

    pygame.display.flip()
    clock.tick(60)
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Árvore de Natal em código — versão Python (pygame) 🎄

A mesma animação da página, feita em Python:
estrela brilhando, partículas verdes formando a árvore,
presentes com textura e laço, pisca-pisca colorido em sequência,
bolinhas penduradas balançando, sininhos, bengalinhas doces,
lua com trenózinho, neve caindo, código rolando embaixo e
FELIZ NATAL dourado.

Como rodar:
    pip install pygame
    python arvore_natal.py

Para testar sem abrir janela (gera uma foto da cena final):
    python arvore_natal.py --foto final.png
"""

import argparse
import math
import random
import sys

import pygame

# ------------------------------------------------------------------
# Configurações da janela (formato de celular em pé)
# ------------------------------------------------------------------
LARGURA = 540
ALTURA = 960
FPS = 60

# Cores que vamos usar (vermelho, verde, azul)
PRETO_AZULADO = (2, 4, 10)
VERDES = [(11, 61, 34), (15, 90, 46), (20, 122, 60),
          (27, 158, 75), (39, 196, 94), (94, 224, 138)]
DOURADO = (255, 211, 77)
BRANCO = (255, 255, 255)
NEVE = (223, 238, 255)

# Cores do pisca-pisca
CORES_LUZ = [(255, 90, 110), (255, 211, 77), (77, 163, 255),
             (94, 224, 138), (255, 159, 67), (199, 125, 255)]

# Linhas de código que rolam embaixo da tela
LINHAS_CODIGO = [
    "for galho in arvore: acender_luzes()",
    "estrela.brilhar(intensidade=1.0)",
    "presentes = [vermelho, azul, verde]",
    "while natal: nevar(); piscar()",
    "guirlanda.espiral(voltas=3)",
    "enfeites.sortear(cores)",
    'print("Feliz Natal!")',
    "particulas.juntar(destino=pinheiro)",
    "neve.cair(devagar=True)",
    "familia.reunir(); abracar()",
]


def limitar(valor, minimo, maximo):
    """Prende um número entre um mínimo e um máximo."""
    return max(minimo, min(maximo, valor))


def misturar(a, b, t):
    """Anda de a até b conforme t (0 = começo, 1 = fim)."""
    return a + (b - a) * t


def suave(t):
    """Movimento que começa rápido e chega devagar (ease-out)."""
    t = limitar(t, 0, 1)
    return 1 - (1 - t) ** 3


def pulo(t):
    """Entrada com um pulinho no final (ease-back), boa pra presente."""
    t = limitar(t, 0, 1)
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def clarear(cor, fator):
    """Clareia (fator > 1) ou escurece (fator < 1) uma cor."""
    return tuple(limitar(int(c * fator), 0, 255) for c in cor)


# ------------------------------------------------------------------
# Geometria da árvore: onde ela fica e qual a largura em cada altura
# ------------------------------------------------------------------
CENTRO_X = LARGURA // 2
TOPO = int(ALTURA * 0.10)      # ponta da árvore
BASE = int(ALTURA * 0.72)      # pé da árvore
MEIA_LARGURA = min(LARGURA * 0.42, (BASE - TOPO) * 0.34)


def largura_arvore(y):
    """Metade da largura da árvore na altura y (3 camadas de pinheiro)."""
    t = (y - TOPO) / (BASE - TOPO)
    if t < 0 or t > 1:
        return 0
    camada = 0 if t < 0.34 else 1 if t < 0.67 else 2
    dentro = (t - camada / 3) * 3
    maximo = [0.42, 0.72, 1.0][camada]
    return MEIA_LARGURA * maximo * (0.25 + 0.75 * dentro)


# ------------------------------------------------------------------
# Criação das pecinhas da cena
# ------------------------------------------------------------------
def criar_particulas():
    """Pontinhos verdes que voam e se juntam formando a árvore."""
    particulas = []
    while len(particulas) < 3600:
        y = random.uniform(TOPO, BASE)
        largura = largura_arvore(y)
        if largura < 2 or random.random() > 0.18 + 0.82 * (largura / MEIA_LARGURA):
            continue
        x = CENTRO_X + random.uniform(-largura, largura)
        borda = abs(x - CENTRO_X) / largura
        luz = limitar(0.75 - borda * 0.55 + (0.25 if x < CENTRO_X else -0.1)
                      + random.uniform(-0.15, 0.15), 0, 1)
        cor = VERDES[min(len(VERDES) - 1, int(luz * len(VERDES)))]
        particulas.append({
            "x": x, "y": y,                                   # lugar final
            "inicio_x": x + random.uniform(-240, 240),        # de onde vem
            "inicio_y": y - random.uniform(240, 670),
            "espera": 1 + (y - TOPO) / (BASE - TOPO) * 3.4 + random.uniform(0, 0.7),
            "tamanho": random.uniform(2.2, 4.6),
            "cor": cor,
            "fase": random.uniform(0, math.tau),
        })
    # Tronco marrom embaixo
    for i in range(90):
        x = CENTRO_X + random.uniform(-MEIA_LARGURA * 0.10, MEIA_LARGURA * 0.10)
        y = random.uniform(BASE, BASE + ALTURA * 0.045)
        particulas.append({
            "x": x, "y": y,
            "inicio_x": x + random.uniform(-60, 60),
            "inicio_y": y - random.uniform(80, 220),
            "espera": 5.2 + random.uniform(0, 0.6),
            "tamanho": random.uniform(2.4, 4.2),
            "cor": [(90, 58, 30), (122, 78, 38), (150, 104, 47)][i % 3],
            "fase": random.uniform(0, math.tau),
        })
    return particulas


def criar_guirlandas():
    """Duas espirais (vermelha e dourada) enroladas na árvore."""
    pontos = []
    for volta in range(2):
        for i in range(151):
            t = i / 150
            y = misturar(TOPO + ALTURA * 0.05, BASE - ALTURA * 0.02, t)
            largura = largura_arvore(y) * 0.96
            angulo = t * 3.2 * math.tau + volta * math.pi
            pontos.append({
                "x": CENTRO_X + math.sin(angulo) * largura,
                "y": y + math.cos(angulo) * ALTURA * 0.012,
                "frente": math.cos(angulo) > -0.25,
                "t": t,
                "cor": DOURADO if volta else (255, 71, 87),
                "raio": random.uniform(1.6, 2.7),
            })
    return pontos


def criar_pisca_pisca():
    """Luzinhas coloridas em espiral, que acendem em sequência."""
    luzes = []
    for i in range(141):
        t = i / 140
        y = misturar(TOPO + ALTURA * 0.045, BASE - ALTURA * 0.015, t)
        largura = largura_arvore(y)
        angulo = t * 3.6 * math.tau + 0.7
        if math.cos(angulo) < -0.35:
            continue  # luz atrás da árvore a gente não vê
        luzes.append({
            "x": CENTRO_X + math.sin(angulo) * largura,
            "y": y + math.cos(angulo) * ALTURA * 0.010,
            "t": t,
            "cor": CORES_LUZ[i % len(CORES_LUZ)],
            "raio": random.uniform(3.2, 4.9),
            "ordem": i,
            "fase": random.uniform(0, math.tau),
        })
    return luzes


def criar_enfeites():
    """Bolinhas maiores, penduradas por um fiozinho (balançam!)."""
    cores = [(77, 163, 255), DOURADO, (255, 90, 110), (126, 224, 255),
             (255, 184, 77), (199, 125, 255), (255, 143, 171)]
    enfeites = []
    for i in range(44):
        y = random.uniform(TOPO + ALTURA * 0.07, BASE - ALTURA * 0.045)
        largura = largura_arvore(y) * 0.86
        x = CENTRO_X + random.uniform(-largura, largura)
        enfeites.append({
            "ancora_x": x, "ancora_y": y - 14,   # onde o fio prende no galho
            "raio": random.uniform(5.2, 9.6),
            "cor": cores[i % len(cores)],
            "espera": 8.5 + random.uniform(0, 1.8),
            "fase": random.uniform(0, math.tau),
            "fio": random.uniform(11, 19),
            "velocidade": random.uniform(0.9, 1.5),
        })
    return enfeites


def criar_detalhes():
    """Detalhezinhos de Natal: sininhos dourados e bengalinhas doces."""
    detalhes = []
    for i in range(22):
        y = random.uniform(TOPO + ALTURA * 0.09, BASE - ALTURA * 0.05)
        largura = largura_arvore(y) * 0.82
        detalhes.append({
            "tipo": "sino" if i % 2 else "bengala",
            "x": CENTRO_X + random.uniform(-largura, largura),
            "y": y,
            "tamanho": random.uniform(9, 14),
            "espera": 9 + random.uniform(0, 1.6),
            "fase": random.uniform(0, math.tau),
        })
    return detalhes


# ------------------------------------------------------------------
# Desenhos
# ------------------------------------------------------------------
def desenhar_estrela(tela, x, y, raio, giro, cor):
    """Estrela de 5 pontas."""
    pontos = []
    for i in range(10):
        r = raio if i % 2 == 0 else raio * 0.45
        angulo = i * math.pi / 5 - math.pi / 2 + giro
        pontos.append((x + math.cos(angulo) * r, y + math.sin(angulo) * r))
    pygame.draw.polygon(tela, cor, pontos)



def desenhar_bolinha(tela, enfeite, tempo):
    """Bolinha pendurada: balança como pêndulo, brilha e gira devagar."""
    k = pulo((tempo - enfeite["espera"]) / 0.55)
    if k <= 0:
        return
    angulo = math.sin(tempo * enfeite["velocidade"] + enfeite["fase"]) * 0.16 * k
    x = enfeite["ancora_x"] + math.sin(angulo) * enfeite["fio"]
    y = enfeite["ancora_y"] + math.cos(angulo) * enfeite["fio"]
    raio = enfeite["raio"] * k
    # Fiozinho dourado
    pygame.draw.line(tela, (255, 211, 77),
                     (enfeite["ancora_x"], enfeite["ancora_y"]), (x, y - raio), 1)
    # Sombra suave atrás, na folhagem
    sombra = pygame.Surface((int(raio * 2.4), int(raio * 2)), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (2, 20, 10, int(80 * k)), sombra.get_rect())
    tela.blit(sombra, (x - raio * 0.85, y - raio * 0.55))
    # Esfera com luz: camadas do escuro (baixo-direita) pro claro (topo-esquerda)
    cor = enfeite["cor"]
    for i in range(8, 0, -1):
        fator = 0.45 + (8 - i) * 0.17
        desloc = (8 - i) * raio * 0.055
        pygame.draw.circle(tela, clarear(cor, fator),
                           (x - desloc, y - desloc), raio * (0.55 + i * 0.056))
    # Faixa brilhante que passeia, como se a bolinha girasse
    faixa_x = x + math.sin(tempo * 0.9 + enfeite["fase"]) * raio * 0.75
    faixa = pygame.Surface((int(raio * 2), int(raio * 2)), pygame.SRCALPHA)
    pygame.draw.ellipse(faixa, (255, 255, 255, 55),
                        (faixa_x - x + raio * 0.8, 0, raio * 0.4, raio * 2))
    mascara = pygame.Surface((int(raio * 2), int(raio * 2)), pygame.SRCALPHA)
    pygame.draw.circle(mascara, (255, 255, 255, 255), (raio, raio), raio)
    faixa.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    tela.blit(faixa, (x - raio, y - raio))
    # Tampinha dourada onde prende o fio
    pygame.draw.rect(tela, (201, 151, 31),
                     (x - raio * 0.26, y - raio * 1.12, raio * 0.52, raio * 0.30))
    pygame.draw.rect(tela, (255, 233, 163),
                     (x - raio * 0.26, y - raio * 1.12, raio * 0.52, raio * 0.10))
    # Brilho principal + faísca que pisca
    pygame.draw.circle(tela, BRANCO, (x - raio * 0.36, y - raio * 0.40),
                       max(1.2, raio * 0.24))
    pisca = max(0.0, math.sin(tempo * 2.4 + enfeite["fase"] * 2))
    if pisca > 0.78:
        alfa = int((pisca - 0.78) * 1000)
        sx, sy, sr = x + raio * 0.42, y - raio * 0.30, raio * 0.55
        pygame.draw.line(tela, (255, 246, 200), (sx - sr, sy), (sx + sr, sy), 2)
        pygame.draw.line(tela, (255, 246, 200), (sx, sy - sr), (sx, sy + sr), 2)


def desenhar_sininho(tela, detalhe, tempo):
    """Sininho dourado balançando, com badalo vermelho."""
    k = pulo((tempo - detalhe["espera"]) / 0.5)
    if k <= 0:
        return
    s = detalhe["tamanho"] * k
    balanco = math.sin(tempo * 2.0 + detalhe["fase"]) * 0.22
    desenho = pygame.Surface((int(s * 2.4), int(s * 3)), pygame.SRCALPHA)
    cx, cy = desenho.get_width() / 2, s * 1.5
    pygame.draw.line(desenho, (255, 211, 77), (cx, cy - s * 1.5), (cx, cy - s * 0.55), 1)
    # Corpo do sino com luz (faixas verticais)
    for i in range(12):
        fator = 1.35 - i * 0.075
        largura_faixa = s * 1.7 / 12
        x0 = cx - s * 0.85 + i * largura_faixa
        altura_faixa = s * (0.7 + 0.45 * abs(i - 5.5) / 5.5)
        pygame.draw.rect(desenho, clarear(DOURADO, fator),
                         (x0, cy + s * 0.62 - altura_faixa, largura_faixa + 1, altura_faixa))
    pygame.draw.rect(desenho, (138, 93, 13),
                     (cx - s * 0.85, cy + s * 0.50, s * 1.7, s * 0.14))
    pygame.draw.circle(desenho, (255, 90, 110), (cx, cy + s * 0.82), s * 0.24)
    pygame.draw.ellipse(desenho, (255, 255, 255, 200),
                        (cx - s * 0.5, cy - s * 0.3, s * 0.3, s * 0.7))
    desenho = pygame.transform.rotate(desenho, -math.degrees(balanco))
    tela.blit(desenho, desenho.get_rect(center=(detalhe["x"], detalhe["y"])))


def desenhar_bengalinha(tela, detalhe, tempo):
    """Bengalinha doce branca com listras vermelhas, balançando de leve."""
    k = pulo((tempo - detalhe["espera"]) / 0.5)
    if k <= 0:
        return
    s = detalhe["tamanho"] * k
    balanco = math.sin(tempo * 1.7 + detalhe["fase"]) * 0.14
    desenho = pygame.Surface((int(s * 2.2), int(s * 3)), pygame.SRCALPHA)
    cx, cy = desenho.get_width() / 2 - s * 0.2, s * 1.5
    # Haste + curva do topo (branca, depois listras vermelhas)
    for cor, largura in (((255, 247, 240), s * 0.52),):
        pygame.draw.line(desenho, cor, (cx, cy + s * 1.15), (cx, cy - s * 0.35),
                         int(largura))
        pygame.draw.arc(desenho, cor,
                        (cx, cy - s * 0.77, s * 0.84, s * 0.84),
                        0, math.pi, int(largura))
    for i in range(5):
        y0 = cy + s * (1.05 - i * 0.52)
        pygame.draw.line(desenho, (230, 57, 80),
                         (cx - s * 0.26, y0), (cx + s * 0.26, y0 - s * 0.33),
                         int(s * 0.30))
    pygame.draw.line(desenho, (255, 255, 255, 170),
                     (cx - s * 0.13, cy + s * 1.05), (cx - s * 0.13, cy - s * 0.30),
                     max(1, int(s * 0.14)))
    desenho = pygame.transform.rotate(desenho, -math.degrees(balanco))
    tela.blit(desenho, desenho.get_rect(center=(detalhe["x"], detalhe["y"])))


def desenhar_lua_e_treno(tela, tempo):
    """Lua crescente discreta e trenózinho cruzando o céu devagar."""
    mx, my, mr = LARGURA * 0.85, ALTURA * 0.085, min(LARGURA, ALTURA) * 0.045
    halo = pygame.Surface((int(mr * 6), int(mr * 6)), pygame.SRCALPHA)
    for i in range(4, 0, -1):
        pygame.draw.circle(halo, (220, 235, 255, 5 + (4 - i) * 5),
                           (halo.get_width() / 2, halo.get_height() / 2), mr * 0.75 * i)
    tela.blit(halo, (mx - halo.get_width() / 2, my - halo.get_height() / 2))
    pygame.draw.circle(tela, (244, 248, 255), (mx, my), mr)
    pygame.draw.circle(tela, (3, 9, 20), (mx + mr * 0.45, my - mr * 0.22), mr * 0.86)
    if tempo <= 8.5:
        return
    ciclo = ((tempo - 8.5) % 26) / 26
    sx = misturar(-LARGURA * 0.18, LARGURA * 1.05, ciclo)
    sy = ALTURA * 0.13 + math.sin(ciclo * 9) * ALTURA * 0.008
    u = min(LARGURA, ALTURA) * 0.0016
    cor = (8, 14, 28)

    def ponto(dx, dy):
        return (sx + dx * u, sy + dy * u)

    # Trenó, saco de presentes e Papai Noel (silhueta simples)
    pygame.draw.polygon(tela, cor, [ponto(-46, 14), ponto(30, 14), ponto(54, -2),
                                    ponto(40, -2), ponto(28, 6), ponto(-38, 6)])
    pygame.draw.line(tela, cor, ponto(-40, 22), ponto(56, 22), max(2, int(4 * u)))
    pygame.draw.ellipse(tela, cor, (sx - 41 * u, sy - 19 * u, 34 * u, 30 * u))
    pygame.draw.circle(tela, cor, ponto(12, -20), 9 * u)
    pygame.draw.polygon(tela, cor, [ponto(2, -26), ponto(26, -34), ponto(20, -20)])
    pygame.draw.ellipse(tela, cor, (sx - 6 * u, sy - 14 * u, 28 * u, 24 * u))
    # Renas na frente, com chifres e perninhas
    for desloc in (86, 132):
        pygame.draw.ellipse(tela, cor,
                            (sx + (desloc - 24) * u, sy - 8 * u, 48 * u, 20 * u))
        pygame.draw.ellipse(tela, cor,
                            (sx + (desloc + 14) * u, sy - 17 * u, 20 * u, 14 * u))
        for a, b in (((desloc + 28, -16), (desloc + 36, -30)),
                     ((desloc + 36, -30), (desloc + 30, -34)),
                     ((desloc + 36, -30), (desloc + 42, -34)),
                     ((desloc - 14, 10), (desloc - 24, 24)),
                     ((desloc + 14, 10), (desloc + 24, 22))):
            pygame.draw.line(tela, cor, ponto(*a), ponto(*b), max(2, int(4 * u)))
    pygame.draw.line(tela, cor, ponto(24, -8), ponto(108, -8), max(2, int(3 * u)))


def desenhar_presente(tela, x, y, largura, altura, caixa, fita,
                      progresso, fase, estampa, tempo):
    """
    Um presente bonitinho: sombra na neve, papel com estampa e luz,
    tampa, fita com brilho e laço detalhado. Ele cai suave, pousa
    com um pulinho e depois balança de leve.
    """
    k = limitar(progresso, 0, 1)
    if k <= 0:
        return
    escala = pulo(k)
    queda = (1 - suave(k)) * -altura * 0.9
    balanco = math.sin(tempo * 1.7 + fase) * 0.018 if k >= 1 else 0
    sobe_desce = math.sin(tempo * 1.7 + fase) * altura * 0.012 if k >= 1 else 0

    # Sombra macia na neve
    sombra = pygame.Surface((int(largura * 1.3), int(altura * 0.4)), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, (91, 127, 166, int(90 * k)), sombra.get_rect())
    tela.blit(sombra, (x - sombra.get_width() / 2, y + altura * 0.88))

    # Desenhamos o presente numa telinha separada, pra poder girar e escalar
    margem = int(largura * 0.45)
    desenho = pygame.Surface((int(largura + margem * 2), int(altura * 1.8)),
                             pygame.SRCALPHA)
    cx = desenho.get_width() / 2
    topo = altura * 0.45  # espaço pro laço
    esq, dir_ = cx - largura / 2, cx + largura / 2

    # Corpo com luz: esquerda clara, direita escura (faixas verticais)
    faixas = 24
    for i in range(faixas):
        fator = 1.28 - (i / faixas) * 0.66
        pygame.draw.rect(desenho, clarear(caixa, fator),
                         (esq + largura * i / faixas, topo,
                          largura / faixas + 1, altura))

    # Estampa do papel de presente
    estampa_surf = pygame.Surface((int(largura), int(altura)), pygame.SRCALPHA)
    if estampa == 0:  # bolinhas
        for linha in range(4):
            for coluna in range(5):
                px = largura * (0.12 + coluna * 0.2) + (largura * 0.09 if linha % 2 else 0)
                pygame.draw.circle(estampa_surf, (255, 255, 255, 55),
                                   (px, altura * (0.16 + linha * 0.24)), largura * 0.035)
    elif estampa == 1:  # listras diagonais
        for i in range(-4, 7):
            pygame.draw.line(estampa_surf, (255, 255, 255, 55),
                             (i * largura * 0.22, altura),
                             (i * largura * 0.22 + altura * 0.6, 0), int(largura * 0.07))
    else:  # estrelinhas
        for linha in range(3):
            for coluna in range(4):
                desenhar_estrela(estampa_surf, largura * (0.16 + coluna * 0.24),
                                 altura * (0.22 + linha * 0.3), largura * 0.05,
                                 0.4, (255, 255, 255, 55))
    desenho.blit(estampa_surf, (esq, topo))

    # Tampa um pouquinho maior, com brilho em cima
    pygame.draw.rect(desenho, clarear(caixa, 1.18),
                     (cx - largura * 0.54, topo - altura * 0.10, largura * 1.08, altura * 0.20))
    pygame.draw.rect(desenho, (255, 255, 255, 90),
                     (cx - largura * 0.54, topo - altura * 0.10, largura * 1.08, altura * 0.06))

    # Fita vertical e horizontal, com sombra e brilho
    pygame.draw.rect(desenho, clarear(fita, 0.72),
                     (cx - largura * 0.085, topo - altura * 0.10, largura * 0.19, altura * 1.10))
    pygame.draw.rect(desenho, fita,
                     (cx - largura * 0.095, topo - altura * 0.10, largura * 0.17, altura * 1.10))
    pygame.draw.rect(desenho, (255, 255, 255, 115),
                     (cx - largura * 0.07, topo - altura * 0.10, largura * 0.045, altura * 1.10))
    pygame.draw.rect(desenho, clarear(fita, 0.85),
                     (esq, topo + altura * 0.44, largura, altura * 0.15))
    pygame.draw.rect(desenho, (255, 255, 255, 70),
                     (esq, topo + altura * 0.44, largura, altura * 0.045))

    # Laço: duas alças, pontas da fita e nó no meio
    for lado in (-1, 1):
        alca = pygame.Surface((int(largura * 0.40), int(altura * 0.30)), pygame.SRCALPHA)
        pygame.draw.ellipse(alca, clarear(fita, 0.78), alca.get_rect())
        pygame.draw.ellipse(alca, fita,
                            alca.get_rect().inflate(-largura * 0.07, -altura * 0.07))
        pygame.draw.ellipse(alca, (255, 255, 255, 100),
                            (largura * 0.10, altura * 0.05, largura * 0.18, altura * 0.09))
        alca = pygame.transform.rotate(alca, -lado * 32)
        desenho.blit(alca, alca.get_rect(
            center=(cx + lado * largura * 0.15, topo - altura * 0.17)))
        # Ponta da fita caindo, com corte em V
        pygame.draw.polygon(desenho, clarear(fita, 0.88), [
            (cx + lado * largura * 0.03, topo - altura * 0.14),
            (cx + lado * largura * 0.20, topo - altura * 0.02),
            (cx + lado * largura * 0.15, topo + altura * 0.16),
            (cx + lado * largura * 0.10, topo + altura * 0.08),
            (cx + lado * largura * 0.045, topo + altura * 0.14),
        ])
    pygame.draw.ellipse(desenho, clarear(fita, 1.12),
                        (cx - largura * 0.085, topo - altura * 0.27,
                         largura * 0.17, altura * 0.20))
    pygame.draw.ellipse(desenho, (255, 255, 255, 130),
                        (cx - largura * 0.06, topo - altura * 0.24,
                         largura * 0.07, altura * 0.08))

    # Brilhinho que passeia pelo presente
    if k >= 1:
        brilho = max(0.0, math.sin(tempo * 2.1 + fase * 2.3))
        if brilho > 0.72:
            alfa = int((brilho - 0.72) * 760)
            sx, sy, sr = cx + largura * 0.30, topo + altura * 0.18, largura * 0.07
            pygame.draw.line(desenho, (255, 246, 200, alfa), (sx - sr, sy), (sx + sr, sy), 2)
            pygame.draw.line(desenho, (255, 246, 200, alfa), (sx, sy - sr), (sx, sy + sr), 2)

    # Escala (pulinho da entrada) e balanço, depois cola na tela
    novo_tamanho = (max(1, int(desenho.get_width() * escala)),
                    max(1, int(desenho.get_height() * escala)))
    desenho = pygame.transform.smoothscale(desenho, novo_tamanho)
    desenho = pygame.transform.rotate(desenho, -math.degrees(balanco))
    centro_y = y + altura / 2 + queda + sobe_desce
    tela.blit(desenho, desenho.get_rect(center=(x, centro_y + altura * 0.18)))


def desenhar_cena(tela, tempo, pecas, fontes):
    """Desenha um quadro da animação no tempo dado (em segundos)."""
    tela.fill(PRETO_AZULADO)

    # Céu estrelado piscando de leve
    for estrela in pecas["estrelas_ceu"]:
        alfa = 0.35 + 0.65 * abs(math.sin(tempo * 0.9 + estrela["fase"]))
        cor = tuple(int(c * alfa) for c in (207, 230, 255))
        pygame.draw.rect(tela, cor, (estrela["x"], estrela["y"],
                                     estrela["r"], estrela["r"]))

    desenhar_lua_e_treno(tela, tempo)

    # Chão de neve
    pygame.draw.ellipse(tela, NEVE,
                        (CENTRO_X - LARGURA * 0.58, ALTURA * 0.753,
                         LARGURA * 1.16, ALTURA * 0.104))
    pygame.draw.ellipse(tela, (190, 216, 246),
                        (CENTRO_X - LARGURA * 0.58, ALTURA * 0.772,
                         LARGURA * 1.16, ALTURA * 0.10))

    # Partículas da árvore se juntando de cima para baixo
    for p in pecas["particulas"]:
        k = suave((tempo - p["espera"]) / 1.5)
        if k <= 0:
            continue
        x = misturar(p["inicio_x"], p["x"], k) + math.sin(tempo * 1.6 + p["fase"]) * 1.1 * k
        y = misturar(p["inicio_y"], p["y"], k)
        tamanho = p["tamanho"] * (0.7 + 0.3 * k)
        pygame.draw.rect(tela, p["cor"],
                         (x - tamanho / 2, y - tamanho / 2, tamanho, tamanho))

    # Guirlandas em espiral
    progresso_guirlanda = limitar((tempo - 7) / 2.5, 0, 1)
    for ponto in pecas["guirlandas"]:
        if ponto["t"] > progresso_guirlanda or not ponto["frente"]:
            continue
        pulso = limitar(0.75 + 0.45 * math.sin(tempo * 3.2 + ponto["t"] * 22), 0.35, 1)
        cor = tuple(int(c * pulso) for c in ponto["cor"])
        pygame.draw.circle(tela, cor, (ponto["x"], ponto["y"]), ponto["raio"])

    # Pisca-pisca: onda de luz correndo pela espiral, suave
    progresso_luz = limitar((tempo - 7.3) / 2.2, 0, 1)
    for luz in pecas["luzes"]:
        if luz["t"] > progresso_luz:
            continue
        onda = 0.5 + 0.5 * math.sin(tempo * 4.6 - luz["ordem"] * 0.55)
        respira = 0.5 + 0.5 * math.sin(tempo * 2.3 + luz["fase"])
        brilho = limitar(0.30 + 0.55 * onda * onda + 0.25 * respira, 0, 1)
        raio = luz["raio"] * (0.85 + 0.40 * brilho)
        # Soquetezinho escuro, como luzinha de verdade no fio
        pygame.draw.rect(tela, (18, 53, 36),
                         (luz["x"] - raio * 0.34, luz["y"] - raio * 1.45,
                          raio * 0.68, raio * 0.62))
        # Halo em volta da luzinha (círculos transparentes)
        halo = pygame.Surface((int(raio * 8), int(raio * 8)), pygame.SRCALPHA)
        centro = halo.get_width() / 2
        pygame.draw.circle(halo, (*luz["cor"], int(255 * (0.04 + 0.10 * brilho))),
                           (centro, centro), raio * 2.05)
        pygame.draw.circle(halo, (*luz["cor"], int(255 * (0.08 + 0.16 * brilho))),
                           (centro, centro), raio * 1.38)
        tela.blit(halo, (luz["x"] - centro, luz["y"] - centro))
        # Bulbo da luzinha com pontinho branco de brilho
        cor = tuple(int(c * (0.55 + 0.45 * brilho)) for c in luz["cor"])
        pygame.draw.circle(tela, cor, (luz["x"], luz["y"]), raio)
        pygame.draw.circle(tela, BRANCO,
                           (luz["x"] - raio * 0.32, luz["y"] - raio * 0.32),
                           max(0.8, raio * 0.34))

    # Bolinhas penduradas balançando + sininhos e bengalinhas
    for enfeite in pecas["enfeites"]:
        desenhar_bolinha(tela, enfeite, tempo)
    for detalhe in pecas["detalhes"]:
        if detalhe["tipo"] == "sino":
            desenhar_sininho(tela, detalhe, tempo)
        else:
            desenhar_bengalinha(tela, detalhe, tempo)

    # Presentes na base, entrando um a um
    base_presentes = ALTURA * 0.755
    unidade = min(LARGURA, ALTURA)
    presentes = [
        (-0.27, 0.02, 0.165, 0.125, (215, 38, 61), DOURADO, 5.6, 0.0, 0),
        (0.27, 0.02, 0.165, 0.125, (29, 111, 209), BRANCO, 5.95, 1.4, 1),
        (-0.115, 0.05, 0.135, 0.10, (20, 154, 76), (255, 90, 110), 6.3, 2.8, 2),
        (0.115, 0.05, 0.135, 0.10, (123, 47, 191), DOURADO, 6.65, 4.1, 0),
        (0.0, 0.065, 0.125, 0.095, (242, 160, 7), (215, 38, 61), 7.0, 5.3, 1),
    ]
    for desloc_x, desloc_y, larg, alt, caixa, fita, espera, fase, estampa in presentes:
        desenhar_presente(
            tela, CENTRO_X + unidade * desloc_x, base_presentes + unidade * desloc_y,
            unidade * larg, unidade * alt, caixa, fita,
            (tempo - espera) / 0.8, fase, estampa, tempo)

    # Estrela do topo com halo dourado
    k_estrela = pulo(tempo / 0.9)
    if k_estrela > 0:
        raio = unidade * 0.075 * k_estrela * (1 + 0.07 * math.sin(tempo * 2.4))
        y_estrela = TOPO - ALTURA * 0.018
        halo = pygame.Surface((int(raio * 7), int(raio * 7)), pygame.SRCALPHA)
        for i in range(5, 0, -1):
            pygame.draw.circle(halo, (255, 214, 90, 5 + (5 - i) * 4),
                               (halo.get_width() / 2, halo.get_height() / 2),
                               raio * 0.48 * i)
        tela.blit(halo, (CENTRO_X - halo.get_width() / 2,
                         y_estrela - halo.get_height() / 2))
        giro = math.sin(tempo * 0.8) * 0.08
        desenhar_estrela(tela, CENTRO_X, y_estrela, raio, giro, DOURADO)
        desenhar_estrela(tela, CENTRO_X, y_estrela, raio * 0.55, giro, (255, 243, 196))

    # Neve caindo
    for floco in pecas["neve"]:
        floco["y"] += floco["velocidade"] / FPS
        floco["x"] += math.sin(tempo * 1.3 + floco["fase"]) * 12 / FPS
        if floco["y"] > ALTURA + 4:
            floco["y"] = -4
            floco["x"] = random.uniform(0, LARGURA)
        if floco["estrela"]:
            r = floco["r"] * 2.1
            giro = tempo * 0.8 + floco["fase"]
            for angulo in (giro, giro + math.pi / 2):
                pygame.draw.line(
                    tela, BRANCO,
                    (floco["x"] - math.cos(angulo) * r, floco["y"] - math.sin(angulo) * r),
                    (floco["x"] + math.cos(angulo) * r, floco["y"] + math.sin(angulo) * r), 2)
        else:
            pygame.draw.circle(tela, BRANCO, (floco["x"], floco["y"]), floco["r"])

    # Código rolando embaixo
    fonte_codigo, fonte_titulo = fontes
    altura_linha = 23
    topo_codigo = ALTURA - altura_linha * 3.2
    for i in range(4):
        indice = int(tempo * 0.55) + i
        linha = LINHAS_CODIGO[indice % len(LINHAS_CODIGO)]
        texto = fonte_codigo.render(linha, True, (57, 224, 122))
        texto.set_alpha(int(255 * (0.16 + 0.10 * i)))
        tela.blit(texto, (14, topo_codigo + i * altura_linha))

    # FELIZ NATAL dourado, letra a letra
    palavra = "FELIZ NATAL"
    larguras = [fonte_titulo.size(letra)[0] for letra in palavra]
    x = CENTRO_X - sum(larguras) / 2
    for i, letra in enumerate(palavra):
        k = suave((tempo - 10.5 - i * 0.13) / 0.7)
        if k > 0 and letra != " ":
            brilho = fonte_titulo.render(letra, True, (255, 190, 40))
            brilho.set_alpha(int(120 * k))
            texto = fonte_titulo.render(letra, True, DOURADO)
            texto.set_alpha(int(255 * k))
            y = ALTURA * 0.895 + (1 - k) * 26
            tela.blit(brilho, (x + 2, y - texto.get_height() / 2 + 2))
            tela.blit(texto, (x, y - texto.get_height() / 2))
        x += larguras[i]


def criar_pecas():
    """Junta todas as pecinhas da cena num dicionário."""
    return {
        "particulas": criar_particulas(),
        "guirlandas": criar_guirlandas(),
        "luzes": criar_pisca_pisca(),
        "enfeites": criar_enfeites(),
        "detalhes": criar_detalhes(),
        "estrelas_ceu": [{"x": random.uniform(0, LARGURA),
                          "y": random.uniform(0, ALTURA * 0.85),
                          "r": random.uniform(0.6, 1.9),
                          "fase": random.uniform(0, math.tau)} for _ in range(170)],
        "neve": [{"x": random.uniform(0, LARGURA),
                  "y": random.uniform(0, ALTURA),
                  "r": random.uniform(1, 3.1),
                  "velocidade": random.uniform(14, 44),
                  "fase": random.uniform(0, math.tau),
                  "estrela": i % 5 == 0} for i in range(130)],
    }


def main():
    parser = argparse.ArgumentParser(description="Árvore de Natal em Python")
    parser.add_argument("--foto", metavar="ARQUIVO",
                        help="salva uma foto da cena final e sai (sem janela)")
    parser.add_argument("--tempo", type=float, default=13.0,
                        help="segundo da animação para a foto (padrão: 13)")
    args = parser.parse_args()

    pygame.init()
    pygame.display.set_caption("Árvore de Natal em Código")
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    fontes = (
        pygame.font.SysFont("consolas,menlo,monospace", 16),
        pygame.font.SysFont("georgia,timesnewroman,serif", 54, bold=True),
    )
    pecas = criar_pecas()

    # Modo foto: desenha um quadro só, salva e termina (bom pra testar)
    if args.foto:
        # Avança a neve até o tempo pedido, pra foto ficar natural
        for _ in range(int(args.tempo * FPS)):
            for floco in pecas["neve"]:
                floco["y"] = (floco["y"] + floco["velocidade"] / FPS) % ALTURA
        desenhar_cena(tela, args.tempo, pecas, fontes)
        pygame.image.save(tela, args.foto)
        print(f"Foto salva em {args.foto} (tempo {args.tempo}s)")
        pygame.quit()
        return

    # Modo normal: animação rodando até fechar a janela
    relogio = pygame.time.Clock()
    inicio = pygame.time.get_ticks()
    rodando = True
    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                rodando = False
        tempo = (pygame.time.get_ticks() - inicio) / 1000
        desenhar_cena(tela, tempo, pecas, fontes)
        pygame.display.flip()
        relogio.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    sys.exit(main())

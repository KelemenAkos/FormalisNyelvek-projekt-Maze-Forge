import sys
import time

try:
    import pygame
except ImportError:
    pygame = None


def run_gui(history: list[dict], step_delay: float = 0.55) -> None:
    if pygame is None:
        print("[HIBA] A --gui módhoz telepítsd a pygame csomagot: pip install pygame")
        sys.exit(1)

    if not history:
        return

    pygame.init()
    grid_w = history[0]["width"]
    grid_h = history[0]["height"]

    TILE = 64
    MARGIN = 24
    SIDEBAR_W = 340
    win_w = MARGIN * 2 + grid_w * TILE + SIDEBAR_W
    win_h = max(MARGIN * 2 + grid_h * TILE, 540)

    screen = pygame.display.set_mode((win_w, win_h))
    pygame.display.set_caption("MazeForge DSL — 2D RPG Szimulátor")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("segoeui", 22, bold=True)
    font_med = pygame.font.SysFont("segoeui", 16, bold=True)
    font_small = pygame.font.SysFont("segoeui", 14)
    font_float = pygame.font.SysFont("segoeui", 20, bold=True)

    # Színpaletta
    BG_DARK = (24, 26, 33)
    PANEL_BG = (34, 38, 48)
    FLOOR_A = (46, 51, 64)
    FLOOR_B = (41, 46, 58)
    VISITED_TINT = (52, 92, 110)
    WALL_MAIN = (95, 102, 118)
    WALL_TOP = (130, 138, 156)
    WALL_SHADOW = (55, 60, 72)

    step_idx = 0
    paused = False
    last_step_time = time.time()

    running = True
    while running:
        now = time.time()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    step_idx = 0
                    last_step_time = now
                elif event.key == pygame.K_RIGHT and step_idx < len(history) - 1:
                    step_idx += 1
                    last_step_time = now
                elif event.key == pygame.K_LEFT and step_idx > 0:
                    step_idx -= 1
                    last_step_time = now

        if not paused and step_idx < len(history) - 1 and (now - last_step_time) >= step_delay:
            step_idx += 1
            last_step_time = now

        state = history[step_idx]
        anim_progress = min(1.0, (now - last_step_time) / max(0.01, step_delay))

        screen.fill(BG_DARK)

        # 1. Pálya és kőlapok kirajzolása
        for y in range(grid_h):
            for x in range(grid_w):
                rx = MARGIN + x * TILE
                ry = MARGIN + y * TILE
                rect = pygame.Rect(rx, ry, TILE, TILE)

                base_col = FLOOR_A if (x + y) % 2 == 0 else FLOOR_B
                pygame.draw.rect(screen, base_col, rect)

                if (x, y) in state["visited"]:
                    pygame.draw.rect(screen, VISITED_TINT, rect.inflate(-10, -10), border_radius=8)

                pygame.draw.rect(screen, (32, 35, 44), rect, 1)

                # Falak (3D hatású kőtömb)
                if (x, y) in state["walls"]:
                    wall_rect = rect.inflate(-6, -6)
                    pygame.draw.rect(screen, WALL_SHADOW, wall_rect.move(0, 3), border_radius=8)
                    pygame.draw.rect(screen, WALL_MAIN, wall_rect, border_radius=8)
                    pygame.draw.rect(screen, WALL_TOP, (wall_rect.x + 4, wall_rect.y + 4, wall_rect.w - 8, 8), border_radius=4)

                # Zárt láda
                if (x, y) in state["chests"]:
                    cx, cy = rx + TILE // 2, ry + TILE // 2
                    box = pygame.Rect(cx - 18, cy - 14, 36, 28)
                    pygame.draw.rect(screen, (184, 122, 38), box, border_radius=6)
                    pygame.draw.rect(screen, (255, 215, 64), box, 3, border_radius=6)
                    pygame.draw.line(screen, (255, 215, 64), (box.left, cy), (box.right, cy), 3)

                # Nyitott láda
                elif (x, y) in state["opened_chests"]:
                    cx, cy = rx + TILE // 2, ry + TILE // 2
                    box = pygame.Rect(cx - 16, cy - 10, 32, 22)
                    pygame.draw.rect(screen, (90, 75, 55), box, border_radius=4)
                    pygame.draw.rect(screen, (140, 120, 90), box, 2, border_radius=4)

        # 2. Szörnyek kirajzolása (élő és legyőzött)
        for name, m in state["monsters"].items():
            mx, my = m["pos"]
            cx = MARGIN + mx * TILE + TILE // 2
            cy = MARGIN + my * TILE + TILE // 2
            if m["hp"] > 0:
                # Vörös szörny test + szemek + kis HP csík
                pygame.draw.circle(screen, (215, 55, 70), (cx, cy + 2), 20)
                pygame.draw.circle(screen, (255, 235, 120), (cx - 7, cy - 3), 4)
                pygame.draw.circle(screen, (255, 235, 120), (cx + 7, cy - 3), 4)
                # Kis HP csík a szörny felett
                bar_w = 40
                hp_ratio = max(0.0, m["hp"] / max(1, m["max_hp"]))
                pygame.draw.rect(screen, (30, 30, 30), (cx - bar_w // 2, cy - 26, bar_w, 6), border_radius=3)
                pygame.draw.rect(screen, (235, 70, 85), (cx - bar_w // 2, cy - 26, int(bar_w * hp_ratio), 6), border_radius=3)
            else:
                # Legyőzött szörny (halvány lila kereszt)
                pygame.draw.line(screen, (150, 90, 190), (cx - 12, cy - 12), (cx + 12, cy + 12), 4)
                pygame.draw.line(screen, (150, 90, 190), (cx + 12, cy - 12), (cx - 12, cy + 12), 4)

        # 3. Hős (Lovag figura pajzzsal és karddal)
        hx, hy = state["hero_pos"]
        hcx = MARGIN + hx * TILE + TILE // 2
        hcy = MARGIN + hy * TILE + TILE // 2
        pygame.draw.circle(screen, (46, 204, 113), (hcx, hcy), 21)
        pygame.draw.circle(screen, (255, 255, 255), (hcx, hcy), 21, 3)
        # Kard penge jobbra
        pygame.draw.line(screen, (220, 230, 245), (hcx + 14, hcy + 6), (hcx + 25, hcy - 14), 4)
        pygame.draw.line(screen, (241, 196, 15), (hcx + 11, hcy + 1), (hcx + 19, hcy + 5), 3)

        # 4. Lebegő sebzés / gyógyulás szöveg
        if state["floating"]:
            (fx, fy), ftext, fcol = state["floating"]
            fcx = MARGIN + fx * TILE + TILE // 2
            fcy = MARGIN + fy * TILE + 12 - int(anim_progress * 26)
            surf = font_float.render(ftext, True, fcol)
            shadow = font_float.render(ftext, True, (15, 15, 20))
            screen.blit(shadow, (fcx - surf.get_width() // 2 + 2, fcy + 2))
            screen.blit(surf, (fcx - surf.get_width() // 2, fcy))

        # 5. Jobb oldali információs panel
        panel_x = MARGIN * 2 + grid_w * TILE
        panel_rect = pygame.Rect(panel_x, MARGIN, SIDEBAR_W - MARGIN, win_h - MARGIN * 2)
        pygame.draw.rect(screen, PANEL_BG, panel_rect, border_radius=12)

        px = panel_x + 18
        py = MARGIN + 18
        screen.blit(font_title.render("MAZEFORGE 2D", True, (100, 230, 180)), (px, py))
        py += 38

        screen.blit(font_med.render(f"Hős: {state['hero_name']}  {state['hero_pos']}", True, (240, 240, 245)), (px, py))
        py += 28

        # Hős HP csík
        hp_bar_w = SIDEBAR_W - MARGIN - 36
        hp_ratio = max(0.0, state["hero_hp"] / max(1, state["hero_max_hp"]))
        hp_col = (46, 204, 113) if hp_ratio > 0.5 else ((241, 196, 15) if hp_ratio > 0.25 else (231, 76, 60))
        pygame.draw.rect(screen, (22, 24, 30), (px, py, hp_bar_w, 22), border_radius=6)
        pygame.draw.rect(screen, hp_col, (px, py, int(hp_bar_w * hp_ratio), 22), border_radius=6)
        hp_txt = font_small.render(f"{state['hero_hp']} / {state['hero_max_hp']} HP", True, (255, 255, 255))
        screen.blit(hp_txt, (px + hp_bar_w // 2 - hp_txt.get_width() // 2, py + 2))
        py += 40

        # Aktuális esemény
        screen.blit(font_med.render("Aktuális esemény:", True, (170, 180, 200)), (px, py))
        py += 24
        ev_text = state["event"]
        screen.blit(font_small.render(ev_text[:38], True, (255, 220, 110)), (px, py))
        if len(ev_text) > 38:
            py += 20
            screen.blit(font_small.render(ev_text[38:76], True, (255, 220, 110)), (px, py))
        py += 40

        # Lépésszámláló és vezérlés súgó
        status_str = "SZÜNETEL" if paused else ("VÉGE" if step_idx == len(history) - 1 else "FUT")
        screen.blit(font_small.render(f"Lépés: {step_idx + 1} / {len(history)}  [{status_str}]", True, (180, 190, 210)), (px, py))
        py = win_h - MARGIN - 95
        for hint in ["[SPACE] Szünet / Folytatás", "[← / →] Léptetés kézzel", "[R] Újrajátszás  |  [ESC] Kilépés"]:
            screen.blit(font_small.render(hint, True, (140, 150, 170)), (px, py))
            py += 22

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
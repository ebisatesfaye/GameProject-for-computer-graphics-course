"""
BRICK BREAKER - Personal Edition
Requires the teacher-provided graphics.py in the same folder.

Controls:
  Left / Right arrows or A / D : Move paddle
  SPACE                       : Pause / resume
  R                           : Restart after game over
  Q / ESC                     : Quit after game over

Power-ups:
  W = Wide paddle (temporary)
  S = Slow ball (temporary)
  + = Extra life
"""

from graphics import GraphWin, Point, Rectangle, Circle, Text, Line, GraphicsError
import time
import random
import json
from pathlib import Path


WIDTH, HEIGHT = 800, 600
FPS_DELAY = 0.012
MAX_LEVEL = 5

SETTINGS_FILE = Path(__file__).with_name("brick_breaker_settings.json")
HIGHSCORE_FILE = Path(__file__).with_name("brick_breaker_highscore.txt")

THEMES = {
    "Neon": {
        "bg": "#101522", "panel": "#202c40", "white": "#f4f7fb",
        "muted": "#aebbd0", "accent": "#ffd166", "secondary": "#4de1d2",
        "red": "#ff647c", "stars": "#34445b"
    },
    "Ocean": {
        "bg": "#071e2b", "panel": "#12384a", "white": "#e8f7ff",
        "muted": "#9fc5d8", "accent": "#55d6ff", "secondary": "#65e6c4",
        "red": "#ff7885", "stars": "#23516a"
    },
    "Sunset": {
        "bg": "#21152b", "panel": "#3b2540", "white": "#fff1e8",
        "muted": "#d4b5bd", "accent": "#ffb36b", "secondary": "#ff6f91",
        "red": "#ff5364", "stars": "#54364f"
    }
}

BRICK_COLORS = [
    "#ff647c", "#ff9f68", "#ffd166", "#65d6a6",
    "#4db6e5", "#9b8cff", "#e879c7"
]

LEVELS = [
    {"rows": 4, "cols": 9, "pattern": "full"},
    {"rows": 5, "cols": 10, "pattern": "full"},
    {"rows": 6, "cols": 10, "pattern": "checker"},
    {"rows": 6, "cols": 10, "pattern": "diamond"},
    {"rows": 7, "cols": 10, "pattern": "full"},
]

BRICK_WIDTH, BRICK_HEIGHT, BRICK_GAP = 65, 22, 7
BRICK_TOP = 105
BALL_RADIUS = 9
PADDLE_HEIGHT = 15
PADDLE_SPEED = 9

DIFFICULTY = {
    "Easy": {"speed": 0.82, "lives": 5},
    "Normal": {"speed": 1.0, "lives": 3},
    "Hard": {"speed": 1.22, "lives": 2},
}


def default_settings():
    return {"difficulty": "Normal", "paddle": "Normal", "theme": "Neon"}


def load_settings():
    settings = default_settings()
    try:
        saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if saved.get("difficulty") in DIFFICULTY:
            settings["difficulty"] = saved["difficulty"]
        if saved.get("paddle") in ("Small", "Normal", "Large"):
            settings["paddle"] = saved["paddle"]
        if saved.get("theme") in THEMES:
            settings["theme"] = saved["theme"]
    except (OSError, ValueError, TypeError):
        pass
    return settings


def save_settings(settings):
    try:
        SETTINGS_FILE.write_text(
            json.dumps(settings, indent=4), encoding="utf-8"
        )
    except OSError:
        pass


def high_score():
    try:
        return max(0, int(HIGHSCORE_FILE.read_text(encoding="utf-8").strip()))
    except (OSError, ValueError):
        return 0


def save_high_score(score):
    try:
        HIGHSCORE_FILE.write_text(str(int(score)), encoding="utf-8")
    except OSError:
        pass


def safe_key(win):
    try:
        return win.checkKey().lower() if win.isOpen() else ""
    except GraphicsError:
        return ""


def safe_mouse(win):
    try:
        return win.checkMouse() if win.isOpen() else None
    except GraphicsError:
        return None


def clear(objects):
    for obj in objects:
        try:
            obj.undraw()
        except Exception:
            pass
    objects.clear()


def text(win, x, y, value, size=14, color=None, style=None):
    obj = Text(Point(x, y), value)
    obj.setTextColor(color or "#ffffff")
    obj.setSize(size)
    if style:
        obj.setStyle(style)
    obj.draw(win)
    return obj


def button(win, bounds, label, fill, text_color="#101522", theme=None):
    x1, y1, x2, y2 = bounds
    rect = Rectangle(Point(x1, y1), Point(x2, y2))
    rect.setFill(fill)
    rect.setOutline(fill)
    rect.draw(win)
    caption = text(win, (x1+x2)/2, (y1+y2)/2, label, 14, text_color, "bold")
    return [rect, caption]


def inside(point, bounds):
    if point is None:
        return False
    x1, y1, x2, y2 = bounds
    return x1 <= point.getX() <= x2 and y1 <= point.getY() <= y2


def draw_background(win, palette):
    win.setBackground(palette["bg"])
    # Fixed seed gives a consistent star field each time.
    rng = random.Random(12)
    for _ in range(58):
        dot = Circle(
            Point(rng.randint(12, WIDTH-12), rng.randint(65, HEIGHT-15)),
            rng.choice([1, 1, 2])
        )
        dot.setFill(palette["stars"])
        dot.setOutline(palette["stars"])
        dot.draw(win)

    for x in (15, WIDTH-15):
        rail = Line(Point(x, 65), Point(x, HEIGHT-15))
        rail.setFill(palette["stars"])
        rail.draw(win)
    top = Line(Point(25, 62), Point(WIDTH-25, 62))
    top.setFill(palette["stars"])
    top.draw(win)


def draw_menu_frame(win, settings):
    palette = THEMES[settings["theme"]]
    draw_background(win, palette)
    objects = []
    objects.append(text(win, 400, 125, "BRICK BREAKER", 30, palette["accent"], "bold"))
    objects.append(text(win, 400, 165, "PERSONAL EDITION", 13, palette["secondary"], "bold"))
    objects.append(text(win, 400, 205, "Choose your settings and collect falling power-ups!", 12, palette["muted"]))

    for row in range(2):
        for col in range(8):
            x, y = 170 + col*58, 245 + row*29
            brick = Rectangle(Point(x, y), Point(x+50, y+20))
            brick.setFill(BRICK_COLORS[(row*3+col) % len(BRICK_COLORS)])
            brick.setOutline(palette["bg"])
            brick.draw(win)
            objects.append(brick)

    objects.extend(button(win, (305, 330, 495, 380), "START GAME", palette["accent"]))
    objects.extend(button(win, (305, 395, 495, 445), "SETTINGS", palette["secondary"]))
    objects.append(text(win, 400, 490, "High score: " + str(high_score()), 14, palette["accent"], "bold"))
    objects.append(text(win, 400, 525, "Move: A/D or arrows     Pause: SPACE", 11, palette["muted"]))
    return objects


def settings_screen(win, settings):
    while win.isOpen():
        palette = THEMES[settings["theme"]]
        draw_background(win, palette)
        objects = []
        objects.append(text(win, 400, 105, "GAME SETTINGS", 27, palette["accent"], "bold"))
        objects.append(text(win, 400, 160, "Click an option to change it", 12, palette["muted"]))

        objects.append(text(win, 245, 225, "DIFFICULTY", 14, palette["white"], "bold"))
        objects.append(text(win, 555, 225, "PADDLE SIZE", 14, palette["white"], "bold"))
        objects.append(text(win, 400, 350, "COLOR THEME", 14, palette["white"], "bold"))

        diff_bounds = (135, 250, 355, 305)
        paddle_bounds = (445, 250, 665, 305)
        theme_bounds = (290, 375, 510, 430)
        back_bounds = (315, 480, 485, 530)

        objects.extend(button(win, diff_bounds, settings["difficulty"], palette["accent"]))
        objects.extend(button(win, paddle_bounds, settings["paddle"], palette["secondary"]))
        objects.extend(button(win, theme_bounds, settings["theme"], palette["accent"]))
        objects.extend(button(win, back_bounds, "BACK", palette["secondary"]))
        objects.append(text(
            win, 400, 565, "Easy: 5 lives | Normal: 3 lives | Hard: 2 lives",
            11, palette["muted"]
        ))

        changed = False
        while win.isOpen() and not changed:
            key = safe_key(win)
            if key in ("escape", "backspace", "return"):
                clear(objects)
                return settings

            mouse = safe_mouse(win)
            if not win.isOpen():
                clear(objects)
                return settings

            if inside(mouse, diff_bounds):
                choices = list(DIFFICULTY)
                settings["difficulty"] = choices[(choices.index(settings["difficulty"])+1) % len(choices)]
                changed = True
            elif inside(mouse, paddle_bounds):
                choices = ["Small", "Normal", "Large"]
                settings["paddle"] = choices[(choices.index(settings["paddle"])+1) % len(choices)]
                changed = True
            elif inside(mouse, theme_bounds):
                choices = list(THEMES)
                settings["theme"] = choices[(choices.index(settings["theme"])+1) % len(choices)]
                changed = True
            elif inside(mouse, back_bounds):
                clear(objects)
                save_settings(settings)
                return settings
            time.sleep(0.025)

        clear(objects)
        save_settings(settings)

    return settings


def main_menu(win, settings):
    while win.isOpen():
        objects = draw_menu_frame(win, settings)
        while win.isOpen():
            key = safe_key(win)
            if key in ("return", "space"):
                clear(objects)
                return "start", settings
            mouse = safe_mouse(win)
            if not win.isOpen():
                clear(objects)
                return "quit", settings
            if inside(mouse, (305, 330, 495, 380)):
                clear(objects)
                return "start", settings
            if inside(mouse, (305, 395, 495, 445)):
                clear(objects)
                settings = settings_screen(win, settings)
                break
            time.sleep(0.02)
    return "quit", settings


def create_bricks(win, level, palette):
    config = LEVELS[min(level-1, len(LEVELS)-1)]
    rows, cols, pattern = config["rows"], config["cols"], config["pattern"]
    total_width = cols*BRICK_WIDTH + (cols-1)*BRICK_GAP
    left = (WIDTH-total_width)/2
    bricks = []

    for row in range(rows):
        for col in range(cols):
            if pattern == "checker" and (row+col) % 2:
                continue
            if pattern == "diamond" and abs(col-(cols-1)/2) > row+1:
                continue
            x1 = left + col*(BRICK_WIDTH+BRICK_GAP)
            y1 = BRICK_TOP + row*(BRICK_HEIGHT+BRICK_GAP)
            brick = Rectangle(Point(x1, y1), Point(x1+BRICK_WIDTH, y1+BRICK_HEIGHT))
            brick.setFill(BRICK_COLORS[(row+level-1) % len(BRICK_COLORS)])
            brick.setOutline(palette["bg"])
            brick.draw(win)
            bricks.append(brick)
    return bricks


def draw_hud(win, score, lives, level, best, palette):
    return [
        text(win, 100, 32, "SCORE: " + str(score), 12, palette["white"], "bold"),
        text(win, 280, 32, "LEVEL: " + str(level), 12, palette["secondary"], "bold"),
        text(win, 500, 32, "BEST: " + str(best), 12, palette["accent"], "bold"),
        text(win, 690, 32, "LIVES: " + str(lives), 12, palette["white"], "bold"),
    ]


def pause_screen(win, palette):
    panel = Rectangle(Point(230, 235), Point(570, 365))
    panel.setFill(palette["panel"])
    panel.setOutline(palette["secondary"])
    panel.draw(win)
    return [
        panel,
        text(win, 400, 285, "PAUSED", 25, palette["accent"], "bold"),
        text(win, 400, 325, "Press SPACE to continue", 13, palette["white"])
    ]


def level_message(win, level, palette):
    panel = Rectangle(Point(220, 235), Point(580, 355))
    panel.setFill(palette["panel"])
    panel.setOutline(palette["secondary"])
    panel.draw(win)
    items = [
        panel,
        text(win, 400, 280, "LEVEL " + str(level), 27, palette["secondary"], "bold"),
        text(win, 400, 320, "Get ready!", 15, palette["white"])
    ]
    start = time.time()
    while win.isOpen() and time.time()-start < 1:
        if safe_key(win) in ("q", "escape"):
            clear(items)
            return False
        time.sleep(0.02)
    clear(items)
    return win.isOpen()


def create_paddle(win, center_x, width, palette):
    paddle = Rectangle(
        Point(center_x-width/2, HEIGHT-55),
        Point(center_x+width/2, HEIGHT-55+PADDLE_HEIGHT)
    )
    paddle.setFill(palette["accent"])
    paddle.setOutline(palette["white"])
    paddle.draw(win)
    return paddle


def create_powerup(win, x, y, kind, palette):
    colors = {"wide": palette["accent"], "slow": palette["secondary"], "life": palette["red"]}
    labels = {"wide": "W", "slow": "S", "life": "+"}
    orb = Circle(Point(x, y), 12)
    orb.setFill(colors[kind])
    orb.setOutline(palette["white"])
    orb.draw(win)
    label = text(win, x, y, labels[kind], 11, palette["bg"], "bold")
    return {"orb": orb, "label": label, "kind": kind}


def remove_powerup(item):
    for key in ("orb", "label"):
        try:
            item[key].undraw()
        except Exception:
            pass


def resize_paddle(win, old_paddle, center_x, width, palette):
    try:
        old_paddle.undraw()
    except Exception:
        pass
    return create_paddle(win, center_x, width, palette)


def game_over_screen(win, won, score, level, best, palette):
    items = []
    heading = "YOU CLEARED ALL LEVELS!" if won else "GAME OVER"
    items.append(text(win, 400, 155, heading, 24, palette["secondary"] if won else palette["red"], "bold"))
    items.append(text(win, 400, 205, "Final score: " + str(score), 17, palette["white"]))
    items.append(text(win, 400, 240, "Level reached: " + str(level), 14, palette["muted"]))
    items.append(text(win, 400, 275, "High score: " + str(best), 15, palette["accent"], "bold"))
    items.extend(button(win, (230, 325, 420, 380), "PLAY AGAIN", palette["secondary"]))
    items.extend(button(win, (455, 325, 565, 380), "MAIN MENU", palette["accent"]))
    items.append(text(win, 400, 435, "R = play again    M = main menu    Q = quit", 12, palette["muted"]))

    while win.isOpen():
        key = safe_key(win)
        if key == "r":
            clear(items)
            return "restart"
        if key == "m":
            clear(items)
            return "menu"
        if key in ("q", "escape"):
            clear(items)
            return "quit"
        mouse = safe_mouse(win)
        if not win.isOpen():
            return "quit"
        if inside(mouse, (230, 325, 420, 380)):
            clear(items)
            return "restart"
        if inside(mouse, (455, 325, 565, 380)):
            clear(items)
            return "menu"
        time.sleep(0.02)
    return "quit"


def play_game(win, settings):
    palette = THEMES[settings["theme"]]
    score = 0
    lives = DIFFICULTY[settings["difficulty"]]["lives"]
    best = high_score()
    base_speed = 5.0 * DIFFICULTY[settings["difficulty"]]["speed"]
    paddle_widths = {"Small": 85, "Normal": 115, "Large": 155}
    normal_paddle_width = paddle_widths[settings["paddle"]]
    level = 1

    while win.isOpen() and level <= MAX_LEVEL:
        draw_background(win, palette)
        hud = draw_hud(win, score, lives, level, best, palette)
        bricks = create_bricks(win, level, palette)

        paddle_width = normal_paddle_width
        paddle = create_paddle(win, WIDTH/2, paddle_width, palette)
        ball = Circle(Point(WIDTH/2, HEIGHT-85), BALL_RADIUS)
        ball.setFill(palette["white"])
        ball.setOutline(palette["secondary"])
        ball.draw(win)

        speed = base_speed + (level-1)*0.8
        dx = speed * random.choice([-1, 1]) * 0.8
        dy = -speed
        powerups = []
        wide_until = 0
        slow_until = 0
        paused = False
        pause_items = []

        if not level_message(win, level, palette):
            return "quit"

        while win.isOpen() and bricks and lives > 0:
            key = safe_key(win)
            if key in ("q", "escape"):
                clear(bricks + hud)
                for item in powerups:
                    remove_powerup(item)
                paddle.undraw()
                ball.undraw()
                return "quit"

            if key == "space":
                paused = not paused
                if paused:
                    pause_items = pause_screen(win, palette)
                else:
                    clear(pause_items)

            if paused:
                time.sleep(0.04)
                continue

            now = time.time()

            # Expire temporary power-ups.
            if wide_until and now >= wide_until:
                center = (paddle.getP1().getX()+paddle.getP2().getX())/2
                paddle_width = normal_paddle_width
                paddle = resize_paddle(win, paddle, center, paddle_width, palette)
                wide_until = 0

            if slow_until and now >= slow_until:
                dx *= 1.35
                dy *= 1.35
                slow_until = 0

            # Paddle movement.
            left = paddle.getP1().getX()
            right = paddle.getP2().getX()
            if key in ("left", "a") and left > 20:
                paddle.move(-PADDLE_SPEED, 0)
            elif key in ("right", "d") and right < WIDTH-20:
                paddle.move(PADDLE_SPEED, 0)

            # Move and bounce the ball.
            old_y = ball.getCenter().getY()
            ball.move(dx, dy)
            bx, by = ball.getCenter().getX(), ball.getCenter().getY()

            if bx-BALL_RADIUS <= 20:
                ball.move(20+BALL_RADIUS-bx, 0)
                dx = abs(dx)
            elif bx+BALL_RADIUS >= WIDTH-20:
                ball.move(WIDTH-20-BALL_RADIUS-bx, 0)
                dx = -abs(dx)
            if by-BALL_RADIUS <= 70:
                ball.move(0, 70+BALL_RADIUS-by)
                dy = abs(dy)

            # Paddle collision and bounce angle.
            ptop = paddle.getP1().getY()
            pleft, pright = paddle.getP1().getX(), paddle.getP2().getX()
            if dy > 0 and old_y+BALL_RADIUS <= ptop and by+BALL_RADIUS >= ptop and pleft-BALL_RADIUS <= bx <= pright+BALL_RADIUS:
                ball.move(0, ptop-(by+BALL_RADIUS))
                dy = -abs(dy)
                center = (pleft+pright)/2
                hit = (bx-center)/(paddle_width/2)
                current_speed = (dx*dx+dy*dy)**0.5
                dx = max(-current_speed*0.88, min(current_speed*0.88, hit*current_speed))
                if abs(dx) < 1.2:
                    dx = 1.2 if dx >= 0 else -1.2
                dy = -(max(2.0, (current_speed*current_speed-dx*dx)**0.5))

            # Brick collision.
            struck = None
            for brick in bricks:
                x1, y1 = brick.getP1().getX(), brick.getP1().getY()
                x2, y2 = brick.getP2().getX(), brick.getP2().getY()
                if bx+BALL_RADIUS >= x1 and bx-BALL_RADIUS <= x2 and by+BALL_RADIUS >= y1 and by-BALL_RADIUS <= y2:
                    struck = brick
                    if old_y+BALL_RADIUS <= y1 or old_y-BALL_RADIUS >= y2:
                        dy = -dy
                    else:
                        dx = -dx
                    break

            if struck:
                struck.undraw()
                bricks.remove(struck)
                score += 10
                hud[0].setText("SCORE: " + str(score))
                if score > best:
                    best = score
                    save_high_score(best)
                    hud[2].setText("BEST: " + str(best))

                # Random power-up drop from a destroyed brick.
                if random.random() < 0.22:
                    kind = random.choices(
                        ["wide", "slow", "life"], weights=[45, 40, 15], k=1
                    )[0]
                    powerups.append(create_powerup(win, bx, by, kind, palette))

            # Move falling power-ups and collect them with the paddle.
            for item in powerups[:]:
                item["orb"].move(0, 2.4)
                item["label"].move(0, 2.4)
                px = item["orb"].getCenter().getX()
                py = item["orb"].getCenter().getY()
                pleft, pright = paddle.getP1().getX(), paddle.getP2().getX()
                ptop = paddle.getP1().getY()

                if py+12 >= ptop and pleft-12 <= px <= pright+12:
                    kind = item["kind"]
                    remove_powerup(item)
                    powerups.remove(item)

                    if kind == "wide":
                        center = (pleft+pright)/2
                        paddle_width = min(normal_paddle_width+65, 210)
                        paddle = resize_paddle(win, paddle, center, paddle_width, palette)
                        wide_until = time.time()+10
                    elif kind == "slow":
                        if not slow_until:
                            dx *= 0.72
                            dy *= 0.72
                        slow_until = time.time()+8
                    elif kind == "life":
                        lives = min(lives+1, 9)
                        hud[3].setText("LIVES: " + str(lives))
                elif py > HEIGHT+20:
                    remove_powerup(item)
                    powerups.remove(item)

            # Ball lost.
            if by-BALL_RADIUS > HEIGHT:
                lives -= 1
                hud[3].setText("LIVES: " + str(lives))
                if lives <= 0:
                    break
                ball.move(WIDTH/2-ball.getCenter().getX(), HEIGHT-85-ball.getCenter().getY())
                dx = speed*random.choice([-1, 1])*0.8
                dy = -speed
                wide_until = 0
                slow_until = 0
                if paddle_width != normal_paddle_width:
                    paddle_width = normal_paddle_width
                    paddle = resize_paddle(
                        win, paddle,
                        (paddle.getP1().getX()+paddle.getP2().getX())/2,
                        paddle_width, palette
                    )

            time.sleep(FPS_DELAY)

        clear(bricks + hud + pause_items)
        for item in powerups:
            remove_powerup(item)
        try:
            paddle.undraw()
            ball.undraw()
        except Exception:
            pass

        if lives <= 0:
            return game_over_screen(win, False, score, level, best, palette)
        if level < MAX_LEVEL:
            level += 1
        else:
            return game_over_screen(win, True, score, level, best, palette)

    return "quit"


def main():
    win = GraphWin("BRICK BREAKER - PERSONAL EDITION", WIDTH, HEIGHT)
    settings = load_settings()

    while win.isOpen():
        action, settings = main_menu(win, settings)
        if action == "quit":
            break

        while win.isOpen():
            result = play_game(win, settings)
            if result == "restart":
                continue
            if result == "menu":
                break
            if result == "quit":
                if win.isOpen():
                    win.close()
                return

    if win.isOpen():
        win.close()


if __name__ == "__main__":
    main()

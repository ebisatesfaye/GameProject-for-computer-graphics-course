from graphics import *
import time
import random

# ---------------------------------------------------------
# PONG GAME - built with the graphics.py library provided
# by the Computer Graphics course.
# ---------------------------------------------------------

WIDTH = 800
HEIGHT = 500
PADDLE_WIDTH = 14
PADDLE_HEIGHT = 90
BALL_RADIUS = 10
PADDLE_SPEED = 7
BALL_SPEED_X = 5
BALL_SPEED_Y = 3
WINNING_SCORE = 2


def make_text(win, x, y, message, size=18, color="white"):
    item = Text(Point(x, y), message)
    item.setTextColor(color)
    item.setSize(size)
    item.setStyle("bold")
    item.draw(win)
    return item

def draw_button(win, x1, y1, x2, y2, label, color):
    button = Rectangle(Point(x1, y1), Point(x2, y2))
    button.setFill(color)
    button.setOutline(color)
    button.setWidth(2)
    button.draw(win)

    button_text = Text(
        Point((x1 + x2) / 2, (y1 + y2) / 2),
        label
    )
    button_text.setTextColor("white")
    button_text.setSize(14)
    button_text.setStyle("bold")
    button_text.draw(win)

    return button

def button_clicked(point, x1, y1, x2, y2):
    return (
        x1 <= point.getX() <= x2 and
        y1 <= point.getY() <= y2
    )

def reset_ball(ball, direction):
    ball.undraw()
    ball = Circle(Point(WIDTH / 2, HEIGHT / 2), BALL_RADIUS)
    ball.setFill("white")
    ball.setOutline("white")
    ball.draw(win)
    vx = direction * BALL_SPEED_X
    vy = random.choice([-1, 1]) * BALL_SPEED_Y
    return ball, vx, vy


def main():
    global win

    win = GraphWin("PONG GAME", WIDTH, HEIGHT)
    win.setBackground("#101820")

    # Center line
    center_line = Line(Point(WIDTH / 2, 25), Point(WIDTH / 2, HEIGHT - 25))
    center_line.setFill("#667085")
    center_line.setWidth(2)
    center_line.draw(win)

    # Paddles
    left_paddle = Rectangle(
        Point(35, HEIGHT / 2 - PADDLE_HEIGHT / 2),
        Point(35 + PADDLE_WIDTH, HEIGHT / 2 + PADDLE_HEIGHT / 2)
    )
    left_paddle.setFill("#00D1FF")
    left_paddle.setOutline("#00D1FF")
    left_paddle.draw(win)

    right_paddle = Rectangle(
        Point(WIDTH - 35 - PADDLE_WIDTH, HEIGHT / 2 - PADDLE_HEIGHT / 2),
        Point(WIDTH - 35, HEIGHT / 2 + PADDLE_HEIGHT / 2)
    )
    right_paddle.setFill("#FF9F1C")
    right_paddle.setOutline("#FF9F1C")
    right_paddle.draw(win)

    # Scoreboard
    left_score = 0
    right_score = 0
    left_score_text = make_text(win, WIDTH / 2 - 65, 35, "0", 24, "#00D1FF")
    right_score_text = make_text(win, WIDTH / 2 + 65, 35, "0", 24, "#FF9F1C")
    make_text(win, WIDTH / 2, HEIGHT - 22, "W/S: LEFT PLAYER     UP/DOWN: RIGHT PLAYER", 10, "#D0D5DD")

    # Ball
    ball = Circle(Point(WIDTH / 2, HEIGHT / 2), BALL_RADIUS)
    ball.setFill("white")
    ball.setOutline("white")
    ball.draw(win)

    vx = BALL_SPEED_X
    vy = BALL_SPEED_Y
    game_over = False
    winner_text = None

    # Main game loop
    while win.isOpen() and not game_over:
        key = win.checkKey()

        # Move left paddle
        if key.lower() == "w":
            if left_paddle.getP1().getY() > 12:
                left_paddle.move(0, -PADDLE_SPEED)
        elif key.lower() == "s":
            if left_paddle.getP2().getY() < HEIGHT - 12:
                left_paddle.move(0, PADDLE_SPEED)

        # Move right paddle
        if key == "Up":
            if right_paddle.getP1().getY() > 12:
                right_paddle.move(0, -PADDLE_SPEED)
        elif key == "Down":
            if right_paddle.getP2().getY() < HEIGHT - 12:
                right_paddle.move(0, PADDLE_SPEED)

        # Move ball
        ball.move(vx, vy)

        ball_center = ball.getCenter()
        bx = ball_center.getX()
        by = ball_center.getY()

        # Bounce from top and bottom walls
        if by - BALL_RADIUS <= 0 or by + BALL_RADIUS >= HEIGHT:
            vy = -vy

        # Paddle positions
        left_top = left_paddle.getP1().getY()
        left_bottom = left_paddle.getP2().getY()
        right_top = right_paddle.getP1().getY()
        right_bottom = right_paddle.getP2().getY()

        # Collision with left paddle
        if (vx < 0 and
            bx - BALL_RADIUS <= left_paddle.getP2().getX() and
            bx - BALL_RADIUS >= left_paddle.getP1().getX() and
            left_top <= by <= left_bottom):
            vx = abs(vx)

        # Collision with right paddle
        if (vx > 0 and
            bx + BALL_RADIUS >= right_paddle.getP1().getX() and
            bx + BALL_RADIUS <= right_paddle.getP2().getX() and
            right_top <= by <= right_bottom):
            vx = -abs(vx)

        # A player scores when the ball passes a paddle
        if bx < 0:
            right_score += 1
            right_score_text.setText(str(right_score))
            if right_score >= WINNING_SCORE:
                game_over = True
            else:
                ball, vx, vy = reset_ball(ball, 1)

        elif bx > WIDTH:
            left_score += 1
            left_score_text.setText(str(left_score))
            if left_score >= WINNING_SCORE:
                game_over = True
            else:
                ball, vx, vy = reset_ball(ball, -1)

        time.sleep(0.015)

    # ================= GAME OVER SCREEN =================

    if win.isOpen():

        # Determine winner
        if left_score > right_score:
            winner = "PLAYER 1 WINS!"
            winner_color = "#00D1FF"
        else:
            winner = "PLAYER 2 WINS!"
            winner_color = "#FF9F1C"

        # Main background panel
        panel = Rectangle(
            Point(150, 110),
            Point(650, 400)
        )
        panel.setFill("#1B263B")
        panel.setOutline("#334155")
        panel.setWidth(3)
        panel.draw(win)

        # Decorative top line
        top_line = Line(
            Point(190, 130),
            Point(610, 130)
        )
        top_line.setFill(winner_color)
        top_line.setWidth(4)
        top_line.draw(win)

        # Game over heading
        make_text(
            win,
            WIDTH / 2,
            160,
            "GAME OVER",
            18,
            "#94A3B8"
        )

        # Winner announcement
        make_text(
            win,
            WIDTH / 2,
            205,
            winner,
            30,
            winner_color
        )

        # Final score
        make_text(
            win,
            WIDTH / 2,
            250,
            "FINAL SCORE",
            13,
            "#CBD5E1"
        )

        make_text(
            win,
            WIDTH / 2,
            278,
            str(left_score) + "   -   " + str(right_score),
            25,
            "white"
        )

        # Play again button
        draw_button(
            win,
            190, 320,
            390, 370,
            "PLAY AGAIN",
            "#087E8B"
        )

        # Quit button
        draw_button(
            win,
            410, 320,
            610, 370,
            "QUIT GAME",
            "#C0392B"
        )

        # Instructions
        make_text(
            win,
            WIDTH / 2,
            385,
            "Click a button or press R / Q",
            10,
            "#94A3B8"
        )

        # Wait for player interaction
        while win.isOpen():

            # Keyboard controls
            key = win.checkKey().lower()

            if key == "r":
                win.close()
                main()
                return

            elif key == "q":
                win.close()
                return

            # Mouse controls
            click = win.checkMouse()

            if click:

                # PLAY AGAIN button
                if button_clicked(
                    click, 190, 320, 390, 370
                ):
                    win.close()
                    main()
                    return

                # QUIT GAME button
                elif button_clicked(
                    click, 410, 320, 610, 370
                ):
                    win.close()
                    return

            time.sleep(0.05)

        win.close()

if __name__ == "__main__":
    main()

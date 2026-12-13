#!/usr/bin/env python3
"""
Step 13: count successful paddle hits and display a score.
"""

from pathlib import Path
from types import SimpleNamespace

from pyggy import (
    color,
    draw_circle,
    draw_clear,
    draw_rect,
    draw_text,
    event,
    event_get,
    game_init,
    game_loop,
    game_quit,
    load_sound,
    play_sound,
    set_config,
    set_render,
    set_update,
)

def config(v):
    """
    Set the ball, paddle, score, and display values.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.ball_color = color('cyan')
    v.paddle_color = color('white')
    v.pg.mouse.set_visible(False)
    v.text_color = color('white')
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.score = 0
    v.ball = SimpleNamespace(
        radius=20,
        x_position=100.0,
        y_position=80.0,
        x_velocity=120.0,
        y_velocity=0.0,
        gravity=600.0,
        rebound=0.85,
    )
    v.paddle = SimpleNamespace(
        x_position=(v.screen_w - 180) / 2,
        y_position=v.screen_h - 60,
        width=180,
        height=16,
        speed=420.0,
    )

set_config(config)


def handle_events(v):
    """
    Close the game when the user requests it.

    Args:
        v: The object containing the game's shared state.
    """

    for evt in event_get():
        if evt.type == event.QUIT:
            game_quit()


def update_paddle(v):
    """
    Move the paddle using the left and right arrow keys.

    Args:
        v: The object containing the game's shared state.
    """

    mouse_x = v.pg.mouse.get_pos()[0]
    v.paddle.x_position = mouse_x - v.paddle.width / 2
    keys = v.pg.key.get_pressed()
    direction = keys[event.K_RIGHT] - keys[event.K_LEFT]
    v.paddle.x_position += direction * v.paddle.speed * v.dt
    v.paddle.x_position = max(0, v.paddle.x_position)
    v.paddle.x_position = min(
        v.screen_w - v.paddle.width,
        v.paddle.x_position,
    )


def update_ball(v):
    """
    Move the ball and update the score after a paddle hit.

    Args:
        v: The object containing the game's shared state.
    """

    ball = v.ball
    old_bottom = ball.y_position + ball.radius
    ball.y_velocity += ball.gravity * v.dt
    ball.x_position += ball.x_velocity * v.dt
    ball.y_position += ball.y_velocity * v.dt
    paddle = v.paddle
    new_bottom = ball.y_position + ball.radius
    inside_x = (
        paddle.x_position
        < ball.x_position
        < paddle.x_position + paddle.width
    )
    crossed_paddle = (
        old_bottom <= paddle.y_position
        and new_bottom >= paddle.y_position
    )

    if ball.y_velocity > 0 and inside_x and crossed_paddle:
        ball.y_position = paddle.y_position - ball.radius
        ball.y_velocity = -abs(ball.y_velocity) * ball.rebound
        v.score += 1
        play_sound(v.bounce_sound)
    elif ball.y_position > v.screen_h + ball.radius:
        ball.x_position = v.screen_w / 2
        ball.y_position = 40
        ball.y_velocity = 0

    if ball.x_position >= v.screen_w - ball.radius:
        ball.x_position = v.screen_w - ball.radius
        ball.x_velocity = -abs(ball.x_velocity)
        play_sound(v.bounce_sound)
    elif ball.x_position <= ball.radius:
        ball.x_position = ball.radius
        ball.x_velocity = abs(ball.x_velocity)
        play_sound(v.bounce_sound)


def update(v):
    """
    Handle events, controls, physics, and scoring.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    update_paddle(v)
    update_ball(v)

set_update(update)


def render(v):
    """
    Draw the game and the current score.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    draw_rect(
        v.paddle_color,
        (
            v.paddle.x_position,
            v.paddle.y_position,
            v.paddle.width,
            v.paddle.height,
        ),
    )
    draw_circle(
        v.ball_color,
        (v.ball.x_position, v.ball.y_position),
        v.ball.radius,
    )
    draw_text(
        f'Score: {v.score}',
        (20, 20),
        font_size=28,
        color=v.text_color,
    )

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 13', fps=60)
    game_loop()

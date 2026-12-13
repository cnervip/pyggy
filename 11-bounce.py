#!/usr/bin/env python3
"""
Step 11: add platforms that the ball can land on.
"""

from pathlib import Path
from types import SimpleNamespace

from pyggy import (
    color,
    draw_circle,
    draw_clear,
    draw_rect,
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

def create_ball(v):
    """
    Create the ball state.

    Args:
        v: The object containing the game's shared state.

    Returns:
        A namespace containing the ball's state.
    """

    return SimpleNamespace(
        radius=20,
        x_position=100.0,
        y_position=40.0,
        x_velocity=120.0,
        y_velocity=0.0,
        gravity=600.0,
        rebound=0.85,
        color=color('red'),
        bottom=v.screen_h - 20,
    )


def config(v):
    """
    Set the display values, ball, and platform rectangles.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.platform_color = color('white')
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.ball = create_ball(v)
    v.platforms = [
        (0, v.screen_h - 20, v.screen_w, 20),
        (180, 520, 240, 16),
        (600, 400, 260, 16),
    ]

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


def update_ball(v):
    """
    Move the ball and test it against every platform.

    Args:
        v: The object containing the game's shared state.
    """

    ball = v.ball
    old_bottom = ball.y_position + ball.radius
    ball.y_velocity += ball.gravity * v.dt
    ball.x_position += ball.x_velocity * v.dt
    ball.y_position += ball.y_velocity * v.dt

    for x, y, width, height in v.platforms:
        new_bottom = ball.y_position + ball.radius
        inside_x = x < ball.x_position < x + width
        crossed_top = old_bottom <= y and new_bottom >= y
        if ball.y_velocity > 0 and inside_x and crossed_top:
            ball.y_position = y - ball.radius
            ball.y_velocity = -abs(ball.y_velocity) * ball.rebound
            play_sound(v.bounce_sound)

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
    Handle events and update the ball.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    update_ball(v)

set_update(update)


def render(v):
    """
    Draw the platforms and the ball.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    for platform in v.platforms:
        draw_rect(v.platform_color, platform)
    draw_circle(
        v.ball.color,
        (v.ball.x_position, v.ball.y_position),
        v.ball.radius,
    )

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 11', fps=60)
    game_loop()

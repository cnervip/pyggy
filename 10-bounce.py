#!/usr/bin/env python3
"""
Step 10: update and draw multiple balls with the same helper functions.
"""

from pathlib import Path
from types import SimpleNamespace

from pyggy import (
    color,
    draw_circle,
    draw_clear,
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

def create_ball(v, x_position, ball_color, x_velocity):
    """
    Create one ball with physics values based on the window.

    Args:
        v: The object containing the game's shared state.
        x_position: The ball's starting horizontal position.
        ball_color: The ball's display color.
        x_velocity: The ball's horizontal speed in pixels per second.

    Returns:
        A namespace containing the ball's state.
    """

    return SimpleNamespace(
        radius=20,
        x_position=x_position,
        y_position=20,
        x_velocity=x_velocity,
        y_velocity=0.0,
        gravity=600.0,
        rebound=0.85,
        top=20,
        bottom=v.screen_h - 20,
        left=20,
        right=v.screen_w - 20,
        color=ball_color,
        bounce_sound=None,
    )


def config(v):
    """
    Set the shared display values and create the balls.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.balls = [
        create_ball(v, 20, color('red'), 120.0),
        create_ball(v, 180, color('yellow'), -90.0),
        create_ball(v, 340, color('cyan'), 60.0),
    ]
    for ball in v.balls:
        ball.bounce_sound = v.bounce_sound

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


def update_ball(ball, dt):
    """
    Apply gravity, movement, and edge collisions to one ball.

    Args:
        ball: The ball state to update.
        dt: The elapsed time since the previous frame in seconds.
    """

    ball.y_velocity += ball.gravity * dt
    ball.x_position += ball.x_velocity * dt
    ball.y_position += ball.y_velocity * dt

    if ball.y_position >= ball.bottom:
        ball.y_position = ball.bottom
        ball.y_velocity = -abs(ball.y_velocity) * ball.rebound
        play_sound(ball.bounce_sound)
    elif ball.y_position <= ball.top:
        ball.y_position = ball.top
        ball.y_velocity = abs(ball.y_velocity)
        play_sound(ball.bounce_sound)

    if ball.x_position >= ball.right:
        ball.x_position = ball.right
        ball.x_velocity = -abs(ball.x_velocity)
        play_sound(ball.bounce_sound)
    elif ball.x_position <= ball.left:
        ball.x_position = ball.left
        ball.x_velocity = abs(ball.x_velocity)
        play_sound(ball.bounce_sound)


def update(v):
    """
    Update every ball after handling window events.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    for ball in v.balls:
        update_ball(ball, v.dt)

set_update(update)


def render(v):
    """
    Clear the window and draw every ball.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    for ball in v.balls:
        draw_circle(ball.color, (ball.x_position, ball.y_position), ball.radius)

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 10', fps=60)
    game_loop()

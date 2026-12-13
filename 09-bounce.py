#!/usr/bin/env python3
"""
Step 9: organize movement and collision logic into helper functions.
"""

from pathlib import Path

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

def config(v):
    """
    Set the ball's time-based physics and display values.

    Args:
        v: The object containing the game's shared state.
    """

    v.gravity = 600.0
    v.radius = 20
    v.x_position = v.radius
    v.y_position = v.radius
    v.x_velocity = 120.0
    v.y_velocity = 0.0
    v.rebound = 0.85
    v.top = v.radius
    v.bottom = v.screen_h - v.radius
    v.left = v.radius
    v.right = v.screen_w - v.radius
    v.background_color = color('black')
    v.ball_color = color('cyan')
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))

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
    Apply gravity, movement, and edge collisions to the ball.

    Args:
        v: The object containing the game's shared state.
    """

    v.y_velocity += v.gravity * v.dt
    v.x_position += v.x_velocity * v.dt
    v.y_position += v.y_velocity * v.dt

    if v.y_position >= v.bottom:
        v.y_position = v.bottom
        v.y_velocity = -abs(v.y_velocity) * v.rebound
        play_sound(v.bounce_sound)
    elif v.y_position <= v.top:
        v.y_position = v.top
        v.y_velocity = abs(v.y_velocity)
        play_sound(v.bounce_sound)

    if v.x_position >= v.right:
        v.x_position = v.right
        v.x_velocity = -abs(v.x_velocity)
        play_sound(v.bounce_sound)
    elif v.x_position <= v.left:
        v.x_position = v.left
        v.x_velocity = abs(v.x_velocity)
        play_sound(v.bounce_sound)


def update(v):
    """
    Run the event and physics helpers for one frame.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    update_ball(v)

set_update(update)


def render(v):
    """
    Clear the window and draw the ball.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    draw_circle(v.ball_color, (v.x_position, v.y_position), v.radius)

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 9', fps=60)
    game_loop()

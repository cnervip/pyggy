#!/usr/bin/env python3
"""
Step 3: make the ball bounce between the top and bottom edges.
"""

from pyggy import (
    color,
    draw_circle,
    draw_clear,
    event,
    event_get,
    game_init,
    game_loop,
    game_quit,
    set_config,
    set_render,
    set_update,
)

def config(v):
    """
    Set the ball's initial physics and display values.

    Args:
        v: The object containing the game's shared state.
    """

    v.gravity = 9.8 / 60
    v.radius = 20
    v.x_position = v.radius
    v.y_position = v.radius
    v.x_velocity = 0.0
    v.y_velocity = 0.0
    v.top = v.radius
    v.bottom = v.screen_h - v.radius
    v.background_color = color('black')
    v.ball_color = color('cyan')

set_config(config)


def update(v):
    """
    Handle events, move the ball, and reverse it at an edge.

    Args:
        v: The object containing the game's shared state.
    """

    for evt in event_get():
        if evt.type == event.QUIT:
            game_quit()

    v.y_velocity += v.gravity
    v.y_position += v.y_velocity

    if v.y_position >= v.bottom:
        v.y_position = v.bottom
        v.y_velocity = -abs(v.y_velocity)
    elif v.y_position <= v.top:
        v.y_position = v.top
        v.y_velocity = abs(v.y_velocity)

set_update(update)


def render(v):
    """
    Clear the window and draw the ball.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    draw_circle(
        v.ball_color,
        (v.x_position, v.y_position),
        v.radius,
    )

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 3', fps=60)
    game_loop()

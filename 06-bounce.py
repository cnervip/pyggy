#!/usr/bin/env python3
"""
Step 6: make every bounce reach half the height of the previous one.
"""

from math import sqrt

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
    v.x_velocity = 2.0
    v.y_velocity = 0.0

    # Height is proportional to vertical speed squared.  Therefore,
    # sqrt(0.5) makes the next height exactly half of the previous height.
    v.rebound = sqrt(0.5)

    v.top = v.radius
    v.bottom = v.screen_h - v.radius
    v.left = v.radius
    v.right = v.screen_w - v.radius
    v.background_color = color('black')
    v.ball_color = color('cyan')

set_config(config)


def update(v):
    """
    Handle events and update the ball's position and bounce height.

    Args:
        v: The object containing the game's shared state.
    """

    for evt in event_get():
        if evt.type == event.QUIT:
            game_quit()

    v.y_velocity += v.gravity
    v.x_position += v.x_velocity
    v.y_position += v.y_velocity

    if v.y_position >= v.bottom:
        v.y_position = v.bottom
        v.y_velocity = -abs(v.y_velocity) * v.rebound
    elif v.y_position <= v.top:
        v.y_position = v.top
        v.y_velocity = abs(v.y_velocity)

    if v.x_position >= v.right:
        v.x_position = v.right
        v.x_velocity = -abs(v.x_velocity)
    elif v.x_position <= v.left:
        v.x_position = v.left
        v.x_velocity = abs(v.x_velocity)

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
    game_init(size=(1280, 720), caption='Bounce - Step 6', fps=60)
    game_loop()

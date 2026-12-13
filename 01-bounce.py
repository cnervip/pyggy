#!/usr/bin/env python3
"""
Step 1: create a window and choose the colors for the game.
"""

from pyggy import (
    color,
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
    Set the values that the game uses.

    Args:
        v: The object containing the game's shared state.
    """

    v.radius = 20
    v.background_color = color('black')
    v.ball_color = color('cyan')

set_config(config)


def update(v):
    """
    Handle events and update the game state.

    Args:
        v: The object containing the game's shared state.
    """

    for evt in event_get():
        if evt.type == event.QUIT:
            game_quit()

set_update(update)


def render(v):
    """
    Clear the window.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 1', fps=60)
    game_loop()

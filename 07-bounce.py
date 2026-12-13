#!/usr/bin/env python3
"""
Step 7: play a sound effect whenever the ball hits an edge.
"""

from math import sqrt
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

def play_bounce_sound(v):
    """
    Lower the sound volume and play it while the bounce is large enough.

    Args:
        v: The object containing the game's shared state.
    """

    if v.bounce_height < v.radius:
        return

    v.sound_volume *= v.sound_fade
    v.bounce_sound.set_volume(v.sound_volume)
    play_sound(v.bounce_sound)


def config(v):
    """
    Set the ball's physics, display values, and sound effect.

    Args:
        v: The object containing the game's shared state.
    """

    v.gravity = 9.8 / 60
    v.radius = 20
    v.x_position = v.radius
    v.y_position = v.radius
    v.x_velocity = 2.0
    v.y_velocity = 0.0

    # Height is proportional to vertical speed squared.
    v.rebound = sqrt(0.5)
    v.sound_volume = 1.0
    v.sound_fade = 0.9
    v.bounce_height = float('inf')

    v.top = v.radius
    v.bottom = v.screen_h - v.radius
    v.left = v.radius
    v.right = v.screen_w - v.radius
    v.background_color = color('black')
    v.ball_color = color('cyan')

    sound_path = Path(__file__).with_name('bounce.mp3')
    v.bounce_sound = load_sound(sound_path)

set_config(config)


def update(v):
    """
    Handle events, move the ball, and play collision sounds.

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
        v.bounce_height = v.y_velocity**2 / (2 * v.gravity)
        play_bounce_sound(v)
    elif v.y_position <= v.top:
        v.y_position = v.top
        v.y_velocity = abs(v.y_velocity)
        play_bounce_sound(v)

    if v.x_position >= v.right:
        v.x_position = v.right
        v.x_velocity = -abs(v.x_velocity)
        play_bounce_sound(v)
    elif v.x_position <= v.left:
        v.x_position = v.left
        v.x_velocity = abs(v.x_velocity)
        play_bounce_sound(v)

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
    game_init(size=(1280, 720), caption='Bounce - Step 7', fps=60)
    game_loop()

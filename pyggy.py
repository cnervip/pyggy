#!/usr/bin/env python3
"""
Small pygame helpers used by the bounce teaching project.
"""

import sys
import types
from random import uniform

import pygame as pg

_config: types.FunctionType
_render: types.FunctionType
_update: types.FunctionType
_running = False
_screen: pg.Surface
_clock: pg.time.Clock
_v = types.SimpleNamespace()
event = types.SimpleNamespace(
    QUIT=pg.QUIT,
    KEYDOWN=pg.KEYDOWN,
    MOUSEBUTTONDOWN=pg.MOUSEBUTTONDOWN,
    K_LEFT=pg.K_LEFT,
    K_RIGHT=pg.K_RIGHT,
    K_SPACE=pg.K_SPACE,
    K_p=pg.K_p,
    K_r=pg.K_r,
    K_ESCAPE=pg.K_ESCAPE,
)

def color(*args, **kwargs) -> pg.Color:
    """
    Create a pygame color.

    Args:
        *args: Positional arguments accepted by ``pygame.Color``.
        **kwargs: Keyword arguments accepted by ``pygame.Color``.

    Returns:
        A pygame ``Color`` object.
    """

    return pg.Color(*args, **kwargs)


def event_get() -> list[pg.event.Event]:
    """
    Return all pending pygame events.

    Returns:
        A list of pending pygame events.
    """

    return pg.event.get()


def load_sound(filename):
    """
    Load a sound effect.

    Args:
        filename: The path to the sound file.

    Returns:
        A pygame ``Sound`` object.
    """

    return pg.mixer.Sound(filename)


def play_sound(sound):
    """
    Stop the current sound and play it again from the beginning.

    Args:
        sound: The pygame ``Sound`` object to play.

    Returns:
        The pygame channel used for playback.
    """

    pg.mixer.stop()
    return sound.play()


def game_init(size=(800, 600), caption='Pyggy Game', fps=60):
    """
    Initialize pygame and the shared game state.

    Args:
        size: The window width and height in pixels.
        caption: The text shown in the window title bar.
        fps: The target number of frames per second.
    """

    global _clock, _config, _running, _screen, _v

    if _config is None:
        raise RuntimeError('Set a configuration function before game_init().')

    pg.init()
    _running = True
    _clock = pg.time.Clock()

    _v = types.SimpleNamespace(
        pg=pg,
        screen_w=size[0],
        screen_h=size[1],
        caption=caption,
        fps=fps,
        dt=1 / fps,
    )
    _screen = pg.display.set_mode((_v.screen_w, _v.screen_h))
    pg.display.set_caption(_v.caption)
    _config(_v)


def game_quit():
    """
    Close pygame and stop the current program.
    """

    global _running

    _running = False
    pg.mouse.set_visible(True)
    pg.quit()
    sys.exit()


def set_config(config):
    """
    Register the function that initializes shared game state.

    Args:
        config: A function accepting the shared state object.
    """

    global _config
    _config = config


def set_update(update):
    """
    Register the function called once per game-loop iteration.

    Args:
        update: A function accepting the shared state object.
    """

    global _update
    _update = update


def set_render(render):
    """
    Register the function that draws one frame.

    Args:
        render: A function accepting the shared state object.
    """

    global _render
    _render = render


def game_loop():
    """
    Run the update, render, and display cycle until pygame quits.
    """

    if _update is None or _render is None:
        raise RuntimeError('Set update and render functions before game_loop().')

    while _running:
        _update(_v)
        _render(_v)
        pg.display.flip()
        _v.dt = _clock.tick(_v.fps) / 1000


def draw_clear(color=(0, 0, 0)):
    """
    Fill the window with one color.

    Args:
        color: The color used to fill the window.
    """

    _screen.fill(color)


def draw_circle(color, center, radius, width=0):
    """
    Draw a circle on the window.

    Args:
        color: The circle's color.
        center: The circle's center coordinates.
        radius: The circle's radius in pixels.
        width: The border width; zero fills the circle.

    Returns:
        The pygame rectangle containing the drawn circle.
    """

    return pg.draw.circle(_screen, color, center, radius, width)


def create_particles(position, count=12):
    """
    Create particles that begin at a position.

    Args:
        position: The particles' starting coordinates.
        count: The number of particles to create.

    Returns:
        A list of particle namespaces.
    """

    return [
        types.SimpleNamespace(
            x=position[0],
            y=position[1],
            x_velocity=uniform(-80, 80),
            y_velocity=uniform(-100, 20),
            life=0.5,
            radius=4,
        )
        for _ in range(count)
    ]


def update_particles(particles, dt):
    """
    Move particles and remove expired ones.

    Args:
        particles: The list of particles to update.
        dt: The elapsed time since the previous frame in seconds.

    Returns:
        The particles that are still alive.
    """

    for particle in particles:
        particle.x += particle.x_velocity * dt
        particle.y += particle.y_velocity * dt
        particle.y_velocity += 300 * dt
        particle.life -= dt
    return [particle for particle in particles if particle.life > 0]


def draw_particles(particles, color):
    """
    Draw all active particles.

    Args:
        particles: The particles to draw.
        color: The particles' color.
    """

    for particle in particles:
        draw_circle(color, (particle.x, particle.y), particle.radius)


def draw_trail(points, color, radius):
    """
    Draw a fading trail from a list of positions.

    Args:
        points: The trail positions, from oldest to newest.
        color: The trail color.
        radius: The current ball radius.
    """

    if not points:
        return

    for index, position in enumerate(points):
        size = max(2, int(radius * (index + 1) / len(points)))
        draw_circle(color, position, size)


def draw_rect(color, rect, width=0):
    """
    Draw a rectangle on the window.

    Args:
        color: The rectangle's color.
        rect: The rectangle coordinates.
        width: The border width; zero fills the rectangle.

    Returns:
        The pygame rectangle containing the drawn shape.
    """

    return pg.draw.rect(_screen, color, rect, width)


def draw_line(color, start_pos, end_pos, width=1):
    """
    Draw an antialiased line on the window.

    Args:
        color: The line's color.
        start_pos: The line's starting coordinates.
        end_pos: The line's ending coordinates.
        width: The line width in pixels.

    Returns:
        The pygame rectangle containing the drawn line.
    """

    return pg.draw.aaline(_screen, color, start_pos, end_pos, width)


def draw_lines(color, closed, pointlist, width=1):
    """
    Draw connected antialiased line segments.

    Args:
        color: The line color.
        closed: Whether to connect the last point to the first point.
        pointlist: The coordinates of the line points.
        width: The line width in pixels.

    Returns:
        The pygame rectangle containing the drawn lines.
    """

    return pg.draw.aalines(_screen, color, closed, pointlist, width)


def draw_polygon(color, pointlist, width=0):
    """
    Draw a polygon on the window.

    Args:
        color: The polygon's color.
        pointlist: The polygon's vertex coordinates.
        width: The border width; zero fills the polygon.

    Returns:
        The pygame rectangle containing the drawn polygon.
    """

    return pg.draw.polygon(_screen, color, pointlist, width)


def draw_ellipse(color, rect, width=0):
    """
    Draw an ellipse on the window.

    Args:
        color: The ellipse's color.
        rect: The enclosing rectangle.
        width: The border width; zero fills the ellipse.

    Returns:
        The pygame rectangle containing the drawn ellipse.
    """

    return pg.draw.ellipse(_screen, color, rect, width)


def draw_arc(color, rect, start_angle, stop_angle, width=1):
    """
    Draw an arc on the window.

    Args:
        color: The arc's color.
        rect: The enclosing rectangle.
        start_angle: The angle where the arc begins.
        stop_angle: The angle where the arc ends.
        width: The arc width in pixels.

    Returns:
        The pygame rectangle containing the drawn arc.
    """

    return pg.draw.arc(_screen, color, rect, start_angle, stop_angle, width)


def draw_text(text, position, font_size=30, color=(255, 255, 255)):
    """
    Draw text on the window.

    Args:
        text: The text to draw.
        position: The text's top-left coordinates.
        font_size: The font size in pixels.
        color: The text color.
    """

    font = pg.font.Font(None, font_size)
    text_surface = font.render(text, True, color)
    _screen.blit(text_surface, position)


def draw_text_center(text, center, font_size=30, color=(255, 255, 255)):
    """
    Draw text centered on a point.

    Args:
        text: The text to draw.
        center: The center coordinates for the text.
        font_size: The font size in pixels.
        color: The text color.
    """

    font = pg.font.Font(None, font_size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=center)
    _screen.blit(text_surface, text_rect)


def draw_text_right(text, right, top, font_size=30, color=(255, 255, 255)):
    """
    Draw text with its right edge at a coordinate.

    Args:
        text: The text to draw.
        right: The x-coordinate of the text's right edge.
        top: The y-coordinate of the text's top edge.
        font_size: The font size in pixels.
        color: The text color.
    """

    font = pg.font.Font(None, font_size)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(top=top, right=right)
    _screen.blit(text_surface, text_rect)


def draw_image(image, position):
    """
    Draw an image on the window.

    Args:
        image: The pygame surface to draw.
        position: The image's top-left coordinates.
    """

    _screen.blit(image, position)

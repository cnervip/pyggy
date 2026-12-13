#!/usr/bin/env python3
"""
Step 15: add a trail and particles when the ball hits the paddle.
"""

from pathlib import Path
from random import uniform
from types import SimpleNamespace

from pyggy import (
    color,
    draw_circle,
    draw_clear,
    draw_rect,
    draw_text,
    draw_text_center,
    draw_text_right,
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

def reset_ball(v):
    """
    Put the ball back at its starting position.

    Args:
        v: The object containing the game's shared state.
    """

    v.ball.x_position = v.screen_w / 2
    v.ball.y_position = 40
    v.ball.x_velocity = 120.0
    v.ball.y_velocity = 0.0


def config(v):
    """
    Set the game objects and visual-effect collections.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.ball_color = color('cyan')
    v.paddle_color = color('white')
    v.pg.mouse.set_visible(False)
    v.text_color = color('white')
    v.particle_color = color('orange')
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.score = 0
    v.paused = False
    v.trail = []
    v.particles = []
    v.ball = SimpleNamespace(
        radius=20,
        x_position=v.screen_w / 2,
        y_position=40.0,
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
    Handle quitting, pausing, and resetting.

    Args:
        v: The object containing the game's shared state.
    """

    for evt in event_get():
        if evt.type == event.QUIT:
            game_quit()
        elif evt.type == event.KEYDOWN and evt.key == event.K_p:
            v.paused = not v.paused
        elif evt.type == event.KEYDOWN and evt.key == event.K_r:
            reset_ball(v)
            v.score = 0
            v.trail.clear()
            v.particles.clear()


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


def spawn_particles(v):
    """
    Create small particles at the ball's current position.

    Args:
        v: The object containing the game's shared state.
    """

    for _ in range(12):
        v.particles.append(
            SimpleNamespace(
                x=v.ball.x_position,
                y=v.ball.y_position + v.ball.radius,
                x_velocity=uniform(-80, 80),
                y_velocity=uniform(20, 100),
                life=0.5,
                radius=4,
            )
        )


def update_effects(v):
    """
    Update the trail and remove expired particles.

    Args:
        v: The object containing the game's shared state.
    """

    v.trail.append((v.ball.x_position, v.ball.y_position))
    if len(v.trail) > 18:
        v.trail.pop(0)

    for particle in v.particles:
        particle.x += particle.x_velocity * v.dt
        particle.y += particle.y_velocity * v.dt
        particle.y_velocity += 300 * v.dt
        particle.life -= v.dt
    v.particles = [
        particle for particle in v.particles if particle.life > 0
    ]


def update_ball(v):
    """
    Move the ball and create particles after a paddle hit.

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
        spawn_particles(v)
    elif ball.y_position > v.screen_h + ball.radius:
        reset_ball(v)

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
    Handle input, physics, and visual effects when active.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    if not v.paused:
        update_paddle(v)
        update_ball(v)
        update_effects(v)

set_update(update)


def render(v):
    """
    Draw the trail, particles, game, score, and pause message.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    for index, position in enumerate(v.trail):
        radius = max(2, int(v.ball.radius * (index + 1) / len(v.trail)))
        draw_circle(color('darkcyan'), position, radius)
    for particle in v.particles:
        draw_circle(
            v.particle_color,
            (particle.x, particle.y),
            particle.radius,
        )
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
    draw_text_right(
        'P: pause   R: reset',
        v.screen_w - 20,
        20,
        font_size=28,
        color=v.text_color,
    )
    if v.paused:
        draw_text_center(
            'PAUSED',
            (v.screen_w / 2, v.screen_h / 2),
            font_size=40,
            color=v.text_color,
        )

set_render(render)

if __name__ == '__main__':
    game_init(size=(1280, 720), caption='Bounce - Step 15', fps=60)
    game_loop()

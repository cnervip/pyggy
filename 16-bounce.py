#!/usr/bin/env python3
"""
Step 16: add rows of bricks and remove a brick when the ball hits it.
"""

from pathlib import Path
from types import SimpleNamespace

from pyggy import (
    color,
    create_particles,
    draw_circle,
    draw_clear,
    draw_particles,
    draw_rect,
    draw_trail,
    event,
    event_get,
    game_init,
    game_loop,
    game_quit,
    load_sound,
    play_sound,
    update_particles,
    set_config,
    set_render,
    set_update,
)

def create_bricks(v):
    """
    Create a grid of colored bricks.

    Args:
        v: The object containing the game's shared state.

    Returns:
        A list of brick rectangles represented by namespaces.
    """

    bricks = []
    colors = [color('red'), color('orange'), color('yellow')]
    columns = 10
    brick_width = 70
    gap = 6
    start_x = (v.screen_w - columns * brick_width - (columns - 1) * gap) / 2
    for row in range(3):
        for column in range(columns):
            bricks.append(
                SimpleNamespace(
                    x=start_x + column * (brick_width + gap),
                    y=60 + row * 28,
                    width=brick_width,
                    height=20,
                    color=colors[row],
                )
            )
    return bricks


def config(v):
    """
    Set the ball, paddle, bricks, and sound effect.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.paddle_color = color('white')
    v.ball_color = color('cyan')
    v.particle_color = color('orange')
    v.trail = []
    v.particles = []
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.bricks = create_bricks(v)
    v.ball = SimpleNamespace(
        radius=20,
        x=640.0,
        y=500.0,
        x_velocity=240.0,
        y_velocity=-300.0,
        gravity=0.0,
    )
    v.paddle = SimpleNamespace(
        x=550.0,
        y=v.screen_h - 45,
        width=180,
        height=16,
        speed=500.0,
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


def spawn_collision_effect(v, position):
    """
    Add particles at a collision position.

    Args:
        v: The object containing the game's shared state.
        position: The collision coordinates.
    """

    v.particles.extend(create_particles(position))


def update_effects(v):
    """
    Update the ball trail and collision particles.

    Args:
        v: The object containing the game's shared state.
    """

    v.trail.append((v.ball.x, v.ball.y))
    if len(v.trail) > 18:
        v.trail.pop(0)
    v.particles = update_particles(v.particles, v.dt)


def update_paddle(v):
    """
    Move the paddle with the keyboard.

    Args:
        v: The object containing the game's shared state.
    """

    keys = v.pg.key.get_pressed()
    direction = keys[event.K_RIGHT] - keys[event.K_LEFT]
    v.paddle.x += direction * v.paddle.speed * v.dt
    v.paddle.x = max(0, min(v.screen_w - v.paddle.width, v.paddle.x))


def update_ball(v):
    """
    Move the ball and remove bricks after collisions.

    Args:
        v: The object containing the game's shared state.
    """

    ball = v.ball
    ball.x += ball.x_velocity * v.dt
    ball.y += ball.y_velocity * v.dt

    if ball.x <= ball.radius or ball.x >= v.screen_w - ball.radius:
        ball.x = max(ball.radius, min(v.screen_w - ball.radius, ball.x))
        ball.x_velocity *= -1
        play_sound(v.bounce_sound)
        spawn_collision_effect(v, (ball.x, ball.y))
    if ball.y <= ball.radius:
        ball.y = ball.radius
        ball.y_velocity = abs(ball.y_velocity)
        play_sound(v.bounce_sound)
        spawn_collision_effect(v, (ball.x, ball.y))

    if (
        ball.y + ball.radius >= v.paddle.y
        and v.paddle.x <= ball.x <= v.paddle.x + v.paddle.width
        and ball.y_velocity > 0
    ):
        ball.y = v.paddle.y - ball.radius
        ball.y_velocity = -abs(ball.y_velocity)
        play_sound(v.bounce_sound)
        spawn_collision_effect(v, (ball.x, ball.y))

    for brick in v.bricks[:]:
        hit = (
            brick.x <= ball.x <= brick.x + brick.width
            and brick.y <= ball.y + ball.radius
            and ball.y - ball.radius <= brick.y + brick.height
        )
        if hit:
            v.bricks.remove(brick)
            ball.y_velocity *= -1
            play_sound(v.bounce_sound)
            spawn_collision_effect(v, (ball.x, ball.y))
            break


def update(v):
    """
    Handle input, paddle movement, and ball physics.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    update_paddle(v)
    update_ball(v)
    update_effects(v)

set_update(update)


def render(v):
    """
    Draw the bricks, paddle, and ball.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    draw_trail(v.trail, color('darkcyan'), v.ball.radius)
    draw_particles(v.particles, v.particle_color)
    for brick in v.bricks:
        draw_rect(brick.color, (brick.x, brick.y, brick.width, brick.height))
    draw_rect(
        v.paddle_color,
        (v.paddle.x, v.paddle.y, v.paddle.width, v.paddle.height),
    )
    draw_circle(v.ball_color, (v.ball.x, v.ball.y), v.ball.radius)

set_render(render)

if __name__ == '__main__':
    game_init(
        size=(10 * 70 + 9 * 6 + 2 * 20, 720),
        caption='Bounce - Step 16',
        fps=60,
    )
    game_loop()

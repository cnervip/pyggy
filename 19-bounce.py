#!/usr/bin/env python3
"""
Step 19: add levels that rebuild the bricks and increase the challenge.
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
    draw_text,
    draw_text_center,
    draw_text_right,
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
    Create more rows as the level increases.

    Args:
        v: The object containing the game's shared state.

    Returns:
        A list of brick namespaces.
    """

    bricks = []
    colors = [color('red'), color('orange'), color('yellow'), color('green')]
    rows = min(4, 2 + v.level)
    columns = 10
    brick_width = 70
    gap = 6
    start_x = (v.screen_w - columns * brick_width - (columns - 1) * gap) / 2
    for row in range(rows):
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


def reset_ball(v):
    """
    Return the ball to the paddle area with the current level speed.

    Args:
        v: The object containing the game's shared state.
    """

    v.ball.x = v.screen_w / 2
    v.ball.y = v.paddle.y - 30
    v.ball.x_velocity = 240.0 + 30 * v.level
    v.ball.y_velocity = -300.0 - 20 * v.level
    v.ball_launched = False


def config(v):
    """
    Set the game objects, level, score, lives, and sound effect.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.paddle_color = color('white')
    v.ball_color = color('cyan')
    v.text_color = color('white')
    v.particle_color = color('orange')
    v.trail = []
    v.particles = []
    v.pg.mouse.set_visible(False)
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.level = 1
    v.score = 0
    v.lives = 3
    v.ball_launched = False
    v.paddle = SimpleNamespace(
        x=550.0,
        y=v.screen_h - 45,
        width=180,
        height=16,
        speed=500.0,
    )
    v.ball = SimpleNamespace(
        radius=20,
        x=640.0,
        y=500.0,
        x_velocity=240.0,
        y_velocity=-300.0,
    )
    v.bricks = create_bricks(v)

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
        elif (
            evt.type == event.KEYDOWN
            and evt.key == event.K_SPACE
        ) or evt.type == event.MOUSEBUTTONDOWN:
            v.ball_launched = True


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
    Move the paddle with the mouse or the keyboard.

    Args:
        v: The object containing the game's shared state.
    """

    v.paddle.x = v.pg.mouse.get_pos()[0] - v.paddle.width / 2
    keys = v.pg.key.get_pressed()
    direction = keys[event.K_RIGHT] - keys[event.K_LEFT]
    v.paddle.x += direction * v.paddle.speed * v.dt
    v.paddle.x = max(0, min(v.screen_w - v.paddle.width, v.paddle.x))


def update_ball(v):
    """
    Move the ball and handle brick, paddle, and life collisions.

    Args:
        v: The object containing the game's shared state.
    """

    if not v.ball_launched:
        return

    ball = v.ball
    ball.x += ball.x_velocity * v.dt
    ball.y += ball.y_velocity * v.dt

    if ball.x <= 10 or ball.x >= v.screen_w - 10:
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
        if (
            brick.x <= ball.x <= brick.x + brick.width
            and brick.y <= ball.y + ball.radius
            and ball.y - ball.radius <= brick.y + brick.height
        ):
            v.bricks.remove(brick)
            v.score += 10
            ball.y_velocity *= -1
            play_sound(v.bounce_sound)
            spawn_collision_effect(v, (ball.x, ball.y))
            break

    if ball.y > v.screen_h + ball.radius:
        v.lives -= 1
        reset_ball(v)

    if not v.bricks:
        v.level += 1
        v.bricks = create_bricks(v)
        reset_ball(v)


def update(v):
    """
    Handle input, controls, physics, scoring, and level changes.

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
    Draw the current level, bricks, paddle, ball, score, and lives.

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
    draw_text(
        f'Level: {v.level}   Score: {v.score}   Lives: {v.lives}',
        (20, 20),
        font_size=28,
        color=v.text_color,
    )
    draw_text_right(
        'Mouse / arrows: move',
        v.screen_w - 20,
        20,
        font_size=22,
        color=v.text_color,
    )
    if not v.ball_launched:
        draw_text_center(
            'Press SPACE or click to launch',
            (v.screen_w / 2, v.screen_h / 2),
            font_size=28,
            color=v.text_color,
        )

set_render(render)

if __name__ == '__main__':
    game_init(
        size=(10 * 70 + 9 * 6 + 2 * 20, 720),
        caption='Bounce - Step 19',
        fps=60,
    )
    game_loop()

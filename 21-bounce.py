#!/usr/bin/env python3
"""
Step 21: add a falling power-up that widens the paddle.
"""

from pathlib import Path
from random import random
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
    Create the brick layout for the current level.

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
    Reset the ball below the bricks.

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
    Set the game, power-up, and sound state.

    Args:
        v: The object containing the game's shared state.
    """

    v.background_color = color('black')
    v.paddle_color = color('white')
    v.ball_color = color('cyan')
    v.text_color = color('white')
    v.pg.mouse.set_visible(False)
    v.powerup_color = color('magenta')
    v.particle_color = color('orange')
    v.trail = []
    v.particles = []
    v.bounce_sound = load_sound(Path(__file__).with_name('bounce.mp3'))
    v.level = 1
    v.score = 0
    v.lives = 3
    v.paused = False
    v.game_over = False
    v.won = False
    v.ball_launched = False
    v.powerups = []
    v.paddle = SimpleNamespace(
        x=550.0,
        y=v.screen_h - 45,
        width=180,
        height=16,
        speed=500.0,
        normal_width=180,
        wide_timer=0.0,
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
    Handle quitting, pausing, and restarting.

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
            if not v.game_over and not v.won:
                v.ball_launched = True
        elif evt.type == event.KEYDOWN and evt.key == event.K_p:
            v.paused = not v.paused
        elif evt.type == event.KEYDOWN and evt.key == event.K_r:
            v.level = 1
            v.score = 0
            v.lives = 3
            v.game_over = False
            v.won = False
            v.powerups.clear()
            v.paddle.width = v.paddle.normal_width
            v.paddle.wide_timer = 0
            v.bricks = create_bricks(v)
            reset_ball(v)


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


def spawn_powerup(v, brick):
    """
    Occasionally create a falling wide-paddle power-up.

    Args:
        v: The object containing the game's shared state.
        brick: The brick that was destroyed.
    """

    if random() < 0.25:
        v.powerups.append(
            SimpleNamespace(
                x=brick.x + brick.width / 2,
                y=brick.y,
                speed=120.0,
                width=18,
                height=18,
            )
        )


def update_powerups(v):
    """
    Move power-ups and apply the wide-paddle effect.

    Args:
        v: The object containing the game's shared state.
    """

    for powerup in v.powerups:
        powerup.y += powerup.speed * v.dt
    for powerup in v.powerups[:]:
        caught = (
            powerup.y + powerup.height >= v.paddle.y
            and v.paddle.x <= powerup.x <= v.paddle.x + v.paddle.width
        )
        if caught:
            v.paddle.width = 280
            v.paddle.wide_timer = 8.0
            v.powerups.remove(powerup)
        elif powerup.y > v.screen_h:
            v.powerups.remove(powerup)

    if v.paddle.wide_timer > 0:
        v.paddle.wide_timer -= v.dt
        if v.paddle.wide_timer <= 0:
            v.paddle.width = v.paddle.normal_width


def update_ball(v):
    """
    Update the ball, bricks, lives, and power-up drops.

    Args:
        v: The object containing the game's shared state.
    """

    if v.game_over or v.won or not v.ball_launched:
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
            spawn_powerup(v, brick)
            play_sound(v.bounce_sound)
            spawn_collision_effect(v, (ball.x, ball.y))
            break

    if ball.y > v.screen_h + ball.radius:
        v.lives -= 1
        if v.lives <= 0:
            v.game_over = True
        else:
            reset_ball(v)

    if not v.bricks:
        v.level += 1
        if v.level > 4:
            v.won = True
        else:
            v.bricks = create_bricks(v)
            reset_ball(v)


def update(v):
    """
    Handle input, paddle control, power-ups, and game physics.

    Args:
        v: The object containing the game's shared state.
    """

    handle_events(v)
    if not v.paused:
        update_paddle(v)
        update_ball(v)
        update_powerups(v)
        update_effects(v)

set_update(update)


def render(v):
    """
    Draw the complete game and its power-ups.

    Args:
        v: The object containing the game's shared state.
    """

    draw_clear(v.background_color)
    draw_trail(v.trail, color('darkcyan'), v.ball.radius)
    draw_particles(v.particles, v.particle_color)
    for brick in v.bricks:
        draw_rect(brick.color, (brick.x, brick.y, brick.width, brick.height))
    for powerup in v.powerups:
        draw_rect(
            v.powerup_color,
            (powerup.x, powerup.y, powerup.width, powerup.height),
        )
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
        'Mouse / arrows: move   P: pause   R: restart',
        v.screen_w - 20,
        20,
        font_size=22,
        color=v.text_color,
    )
    if v.paused:
        message = 'PAUSED'
    elif v.game_over:
        message = 'GAME OVER - press R'
    elif v.won:
        message = 'YOU WIN - press R'
    else:
        message = None
    if message is not None:
        draw_text_center(
            message,
            (v.screen_w / 2, v.screen_h / 2),
            font_size=28,
            color=v.text_color,
        )
    elif not v.ball_launched:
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
        caption='Bounce - Step 21',
        fps=60,
    )
    game_loop()

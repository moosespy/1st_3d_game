import pygame as py
import sys
import math
py.init()

width = 1000
height = 1000
fov = math.pi / 3
num_rays = 100
delta_angle = fov/num_rays
scale = width // num_rays
tile = 64
screen = py.display.set_mode((width, height))
clock = py.time.Clock()

map = [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1]
]

black = [0, 0, 0]
gray = [128, 128, 128]
white = [255, 255, 255]

p_x, p_y = 1.5 * tile, 1.5 * tile
p_angle = 0.0

def raycast():
    start_angle = p_angle - fov / 2
    for ray in range(num_rays):
        angle = start_angle + ray * delta_angle
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)
        for depth in range(1, 800, 4):
            target_x = p_x + depth * cos_a
            target_y = p_y + depth * sin_a
            col = int(target_x // tile)
            row = int(target_y // tile)
            if map[row][col] == 1:
                depth *= math.cos(p_angle - angle)
                proj_height = min(height, (tile * height) / (depth + 0.0001))
                py.draw.rect(screen, gray, (ray * scale, (height - proj_height) // 2, scale + 1, proj_height))
                break

run = True
while run:
    for e in py.event.get():
        if e.type == py.QUIT:
            run = False
    
    keys = py.key.get_pressed()
    if keys[py.K_LEFT]:
        p_angle -= 0.04
    if keys[py.K_RIGHT]:
        p_angle += 0.04
    if keys[py.K_UP]:
        p_x += math.cos(p_angle) * 3
        p_y += math.sin(p_angle) * 3
    if keys[py.K_DOWN]:
        p_x -= math.cos(p_angle) * 3
        p_y -= math.sin(p_angle) * 3
    if keys[py.K_w]:
        p_x += 3
    if keys[py.K_s]:
        p_x -= 3
    if keys[py.K_a]:
        p_y -= 3
    if keys[py.K_d]:
        p_y += 3

    screen.fill(black)
    py.draw.rect(screen, white, (0, height // 2, width, height // 2))
    raycast()
    dt = min(clock.tick(45) / 1000, 0.05)
    py.display.update()
import pygame as py
import sys
import math
py.init()

width = 1000
height = 500
fov = math.pi / 3
num_rays = 250 #if lagginess, reduce this first
delta_angle = fov/num_rays
scale = width // num_rays
tile = 64
screen = py.display.set_mode((width, height))
p1_screen = py.Surface((width/2, height))
p2_screen = py.Surface((width/2, height))
clock = py.time.Clock()

map = [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 0, 1, 0, 1],
    [1, 0, 1, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 0, 2, 0, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1]
]

sky = [136, 205, 250]
wall = [205, 133, 63]
hay = [255, 255, 0]
ground = [124, 250, 0]
black = [0, 0, 0]

p1_x, p1_y = 1.5 * tile, 1.5 * tile
p1_angle = 0.0
p2_x, p2_y = 6.5 * tile, 6.5 * tile
p2_angle = 180.0

def raycast(screen, p_angle, p_x, p_y):
    start_angle = p_angle - fov / 2
    for ray in range(num_rays):
        angle = start_angle + ray * delta_angle
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)
        for depth in range(1, round(width), 1):
            target_x = p_x + depth * cos_a
            target_y = p_y + depth * sin_a
            col = int(target_x // tile)
            row = int(target_y // tile)
            if map[row][col] == 1:
                depth *= math.cos(p_angle - angle)
                proj_height = min(height, (tile * height) / (depth + 0.0001))
                color_adjust = 3
                py.draw.rect(screen, (int(max(wall[0] - (depth/color_adjust), 0)), int(max(wall[1] - (depth/color_adjust), 0)), int(max(wall[2] - (depth/color_adjust), 0))), (ray * scale, (height - proj_height) // 2, scale + 1, proj_height))
                break
            elif map[row][col] == 2:
                depth *= math.cos(p_angle - angle)
                proj_height = min(height, (tile * height) / (depth + 0.0001))
                color_adjust = 3
                py.draw.rect(screen, (int(max(hay[0] - (depth/color_adjust), 0)), int(max(hay[1] - (depth/color_adjust), 0)), int(max(hay[2] - (depth/color_adjust), 0))), (ray * scale, (height - proj_height) // 2, scale + 1, proj_height))
                break

run = True
while run:
    for e in py.event.get():
        if e.type == py.QUIT:
            run = False
    
    keys = py.key.get_pressed()
    dx = math.cos(p1_angle) * 3
    dy = math.sin(p1_angle) * 3
    if keys[py.K_LEFT]:
        if map[int(p1_y//tile)][int(p1_x//tile)] != 1:
            p1_angle -= 0.04
    elif keys[py.K_RIGHT]:
        if map[int(p1_y//tile)][int(p1_x//tile)] != 1:
            p1_angle += 0.04
    if keys[py.K_UP]:
        if map[int(p1_y//tile)][int((p1_x+dx)//tile)] != 1:
            p1_x += dx
        if map[int((p1_y+dy)//tile)][int(p1_x//tile)] != 1:
            p1_y += dy
    elif keys[py.K_DOWN]:
        if map[int(p1_y//tile)][int((p1_x-dx)//tile)] != 1:
            p1_x -= dx
        if map[int((p1_y-dy)//tile)][int(p1_x//tile)] != 1:
            p1_y -= dy
    dx = math.cos(p2_angle) * 3
    dy = math.sin(p2_angle) * 3
    if keys[py.K_a]:
        if map[int(p2_y//tile)][int(p2_x//tile)] != 1:
            p2_angle -= 0.04
    elif keys[py.K_d]:
        if map[int(p2_y//tile)][int(p2_x//tile)] != 1:
            p2_angle += 0.04
    if keys[py.K_w]:
        if map[int(p2_y//tile)][int((p2_x+dx)//tile)] != 1:
            p2_x += dx
        if map[int((p2_y+dy)//tile)][int(p2_x//tile)] != 1:
            p2_y += dy
    elif keys[py.K_s]:
        if map[int(p2_y//tile)][int((p2_x-dx)//tile)] != 1:
            p2_x -= dx
        if map[int((p2_y-dy)//tile)][int(p2_x//tile)] != 1:
            p2_y -= dy

    p1_screen.fill(sky)
    p2_screen.fill(sky)
    py.draw.rect(p1_screen, ground, (0, height // 2, width // 2, height // 2))
    py.draw.rect(p2_screen, ground, (0, height // 2, width // 2, height // 2))
    raycast(p1_screen, p1_angle, p1_x, p1_y)
    raycast(p2_screen, p2_angle, p2_x, p2_y)
    screen.blit(p1_screen, (0, 0))
    screen.blit(p2_screen, (width//2, 0))
    py.draw.line(screen, black, (width//2, 0), (width//2, height), width=2)
    dt = min(clock.tick(45) / 1000, 0.05)
    py.display.update()
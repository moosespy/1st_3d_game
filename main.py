import pygame as py
import sys
import math
import random
py.init()

width = 1000
height = 500
screen = py.display.set_mode((width, height))

fov = math.pi / 3
num_rays = 150 #if lagginess, reduce this first
delta_angle = fov/num_rays
scale = width // num_rays
tile = 64
vsmem = 4
p1_screen = py.Surface((width/2, height))
p2_screen = py.Surface((width/2, height))

clock = py.time.Clock()
small_font = py.font.SysFont(None, 24)
font = py.font.SysFont(None, 35)
big_font = py.font.SysFont(None, 60)
p1_score = 0
p2_score = 0
gamestate_1 = 'menu'
gamestate_2 = 'menu'

map = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 1, 0, 0, 0, 3, 1],
    [1, 0, 3, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 2, 0, 0, 1, 1],
    [1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
    [1, 3, 0, 0, 0, 0, 0, 0, 0, 3, 1],
    [1, 3, 3, 3, 1, 0, 0, 0, 0, 0, 1],
    [1, 0, 0, 3, 1, 0, 0, 0, 0, 1, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
]

sky = [136, 205, 250]
wall = [205, 133, 63]
hay = [255, 255, 0]
web = [255, 255, 255]
gold = [212, 175, 55]
ground = [124, 250, 0]
black = [0, 0, 0]
p1_color = [0, 255, 0]
p2_color = [0, 0, 255]

p1_x, p1_y = (random.randint(1, 7) + 0.5) * tile, (random.randint(1, 6) + 0.5) * tile
p1_angle = 0.0 * math.pi/180
p1_speed = 1
p1_turn = 0.04
p2_x, p2_y = (random.randint(1, 7) + 0.5) * tile, (random.randint(1, 6) + 0.5) * tile
p2_angle = 90.0 * math.pi/180
p2_speed = 1
p2_turn = 0.04

cost1_1 = 25
cost1_2 = 25
cost2_1 = cost1_1
cost2_2 = cost1_2

coins = []
for i in range(100):
    coins.append({'x': random.randint(0, len(map[0]) * tile - 1), 'y': random.randint(0, len(map) * tile - 1), 'color': gold})

def raycast(screen, p_angle, p_x, p_y):
    wall_distances = []
    start_angle = p_angle - fov / 2
    for ray in range(num_rays):
        angle = start_angle + ray * delta_angle
        sin_a = math.sin(angle)
        cos_a = math.cos(angle)
        wall_distance = float('inf')
        last_floor_y = height
        floor_start = None
        for depth in range(1, round(width), vsmem):
            target_x = p_x + depth * cos_a
            target_y = p_y + depth * sin_a
            col = int(target_x // tile)
            row = int(target_y // tile)
            wall_distance = depth * math.cos(p_angle - angle)
            cdepth = depth * math.cos(p_angle - angle)
            color_adjust = 3
            proj_height = min(height, (tile * height) / (cdepth + 0.0001))
            floor_y = int((height + proj_height) // 2)
            if map[row][col] != 3 and floor_start is not None:
                if floor_y < floor_start:
                    if floor_y < last_floor_y:
                        py.draw.rect(screen, (int(max(web[0] - (cdepth/color_adjust), 0)), int(max(web[1] - (cdepth/color_adjust), 0)), int(max(web[2] - (cdepth/color_adjust), 0))), (ray * scale, floor_y, scale + 1, floor_start - floor_y))
                    floor_start = None
            if map[row][col] == 1:
                py.draw.rect(screen, (int(max(wall[0] - (cdepth/color_adjust), 0)), int(max(wall[1] - (cdepth/color_adjust), 0)), int(max(wall[2] - (cdepth/color_adjust), 0))), (ray * scale, (height - proj_height) // 2, scale + 1, proj_height))
                break
            elif map[row][col] == 2:
                py.draw.rect(screen, (int(max(hay[0] - (cdepth/color_adjust), 0)), int(max(hay[1] - (cdepth/color_adjust), 0)), int(max(hay[2] - (cdepth/color_adjust), 0))), (ray * scale, (height - proj_height) // 2, scale + 1, proj_height))
                break
            elif map[row][col] == 3:
                if floor_start is None:
                    floor_start = last_floor_y
            if floor_y < last_floor_y:
                last_floor_y = floor_y
        wall_distances.append(wall_distance)
    return wall_distances

def render_coins(screen, p_x, p_y, p_angle, wall_distances, score):
    for c in coins:
        dx = c['x'] - p_x
        dy = c['y'] - p_y
        dist = math.hypot(dx, dy)
        if dist < 0.4 * tile:
            c['x'] = random.randint(0, len(map[0]) * tile - 1)
            c['y'] = random.randint(0, len(map) * tile - 1)
            while 1:
                if map[int(c['y'] // tile)][int(c['x'] // tile)] in (1, 2):
                    c['x'] = random.randint(0, len(map[0]) * tile - 1)
                    c['y'] = random.randint(0, len(map) * tile - 1)
                else:
                    break
            score += 1
            continue
        angle = math.atan2(dy, dx)
        angle = (angle - p_angle + math.pi) % (2 * math.pi) - math.pi    
        dist = dist * math.cos(angle)
        sprite_size = min(height, (tile * height / 10) / (dist + 0.0001))
        screen_x = (0.5 + angle / fov) * width
        screen_y = height // 2 + sprite_size * 4.5
        start_ray = int((screen_x - sprite_size / 2) // scale)
        end_ray = int((screen_x + sprite_size / 2) // scale)
        for ray in range(max(0, start_ray), min(num_rays, end_ray + 1)):
            if dist < wall_distances[ray]:
                norm_x = ((ray * scale) - screen_x) / (sprite_size / 2 + 0.0001)
                if abs(norm_x) <= 1.0:
                    slice_h = sprite_size * math.sqrt(1 - norm_x ** 2)
                    py.draw.rect(screen, c['color'], (ray * scale, screen_y - slice_h / 2, scale + 1, slice_h))
    return score
def render_player(screen, px, p_y, p_angle, px2, py2, color, wall_distances):
    dx = px2 - px
    dy = py2 - p_y
    dist = math.hypot(dx, dy)
    angle = math.atan2(dy, dx)
    angle = (angle - p_angle + math.pi) % (2 * math.pi) - math.pi
    dist = dist * math.cos(angle)
    player_size = min(height, (tile * height / 2) / (dist + 0.0001))
    screen_x = (0.5 + angle / fov) * width
    screen_y = height // 2 + player_size * 0.5
    start_ray = int((screen_x - player_size / 2) // scale)
    end_ray = int((screen_x + player_size / 2) // scale)
    for ray in range(max(0, start_ray), min(num_rays, end_ray + 1)):
        if dist < wall_distances[ray]:
            norm_x = ((ray * scale) - screen_x) / (player_size / 2 + 0.0001)
            if abs(norm_x) <= 1.0:
                slice_h = player_size * math.sqrt(1 - norm_x ** 2)
                py.draw.rect(screen, color, (ray * scale, screen_y - slice_h / 2, scale + 1, slice_h))

run = True
while run:
    for e in py.event.get():
        if e.type == py.QUIT:
            run = False
    keys = py.key.get_pressed()
    if gamestate_1 == 'menu':
        start_text = big_font.render("Press 't' to start.", True, black)
        stextrect = start_text.get_rect(center=(width//2, 30))
        if keys[py.K_t]:
            gamestate_1 = 'playing'
            gamestate_2 = 'playing'

    if gamestate_1 == 'playing':
        dx = math.cos(p1_angle) * 3 * p1_speed
        dy = math.sin(p1_angle) * 3 * p1_speed
        if keys[py.K_a]:
            if map[int(p1_y//tile)][int(p1_x//tile)] not in (1, 2):
                p1_angle -= p1_turn
        elif keys[py.K_d]:
            if map[int(p1_y//tile)][int(p1_x//tile)] not in (1, 2):
                p1_angle += p1_turn
        if keys[py.K_w]:
            if map[int(p1_y//tile)][int((p1_x+dx)//tile)] not in (1, 2):
                if map[int(p1_y//tile)][int((p1_x+dx)//tile)] == 3:
                    p1_x += dx/2
                else:
                    p1_x += dx
            if map[int((p1_y+dy)//tile)][int(p1_x//tile)] not in (1, 2):
                if map[int((p1_y+dy)//tile)][int(p1_x//tile)] == 3:
                    p1_y += dy/2
                else:
                    p1_y += dy
        elif keys[py.K_s]:
            if map[int(p1_y//tile)][int((p1_x-dx)//tile)] not in (1, 2):
                if map[int(p1_y//tile)][int((p1_x-dx)//tile)] == 3:
                    p1_x -= dx/2
                else:
                    p1_x -= dx
            if map[int((p1_y-dy)//tile)][int(p1_x//tile)] not in (1, 2):
                if map[int((p1_y-dy)//tile)][int(p1_x//tile)] == 3:
                    p1_y -= dy/2
                else:
                    p1_y -= dy
        if keys[py.K_r]:
            gamestate_1 = 'shop'
    if gamestate_2 == 'playing':
        dx = math.cos(p2_angle) * 3 * p2_speed
        dy = math.sin(p2_angle) * 3 * p2_speed
        if keys[py.K_LEFT]:
            if map[int(p2_y//tile)][int(p2_x//tile)] not in (1, 2):
                p2_angle -= p2_turn
        elif keys[py.K_RIGHT]:
            if map[int(p2_y//tile)][int(p2_x//tile)] not in (1, 2):
                p2_angle += p2_turn
        if keys[py.K_UP]:
            if map[int(p2_y//tile)][int((p2_x+dx)//tile)] not in (1, 2):
                if map[int(p2_y//tile)][int((p2_x+dx)//tile)] == 3:
                    p2_x += dx/2
                else:
                    p2_x += dx
            if map[int((p2_y+dy)//tile)][int(p2_x//tile)] not in (1, 2):
                if map[int((p2_y+dy)//tile)][int(p2_x//tile)] == 3:
                    p2_y += dy/2
                else:
                    p2_y += dy
        elif keys[py.K_DOWN]:
            if map[int(p2_y//tile)][int((p2_x-dx)//tile)] not in (1, 2):
                if map[int(p2_y//tile)][int((p2_x-dx)//tile)] == 3:
                    p2_x -= dx/2
                else:
                    p2_x -= dx
            if map[int((p2_y-dy)//tile)][int(p2_x//tile)] not in (1, 2):
                if map[int((p2_y-dy)//tile)][int(p2_x//tile)] == 3:
                    p2_y -= dy/2
                else:
                    p2_y -= dy
        if keys[py.K_p]:
            gamestate_2 = 'shop'

    if gamestate_1 == 'shop':
        shop_text1 = small_font.render("Press 'e' to exit the shop.", True, black)
        shop_text1_1 = small_font.render(f"Spend {cost1_1} coins to move faster! Press '1' to purchase.", True, black)
        shop_text1_2 = small_font.render(f"Spend {cost1_2} coins to turn sharper! Press '2' to purchase.", True, black)
        shop_rect1 = shop_text1.get_rect(center = (width // 4, 80))
        shop_rect1_1 = shop_text1_1.get_rect(center = (width // 4, 100))
        shop_rect1_2 = shop_text1_2.get_rect(center = (width // 4, 120))
        if keys[py.K_1] and p1_score >= cost1_1:
            p1_score -= cost1_1
            p1_speed += 0.5
            cost1_1 += 25
        elif keys[py.K_2] and p1_score >= cost1_2:
            p1_score -= cost1_2
            p1_turn += 0.01
            cost1_2 += 25
        if keys[py.K_e]:
            gamestate_1 = 'playing'
    if gamestate_2 == 'shop':
        shop_text2 = small_font.render("Press 'o' to exit the shop.", True, black)
        shop_text2_1 = small_font.render(f"Spend {cost2_1} coins to move faster! Press '8' to purchase.", True, black)
        shop_text2_2 = small_font.render(f"Spend {cost2_2} coins to turn sharper! Press '9' to purchase.", True, black)
        shop_rect2 = shop_text2.get_rect(center = (width // 4, 80))
        shop_rect2_1 = shop_text2_1.get_rect(center = (width // 4, 100))
        shop_rect2_2 = shop_text2_2.get_rect(center = (width // 4, 120))
        if keys[py.K_8] and p2_score >= cost2_1:
            p2_score -= cost2_1
            p2_speed += 0.5
            cost2_1 += 25
        elif keys[py.K_9] and p2_score >= cost2_2:
            p2_score -= cost2_2
            p2_turn += 0.01
            cost2_2 += 25
        if keys[py.K_o]:
            gamestate_2 = 'playing'  

    if keys[py.K_b]:
        gamestate_1 = 'settings'
        gamestate_2 = 'settings'
    if gamestate_1 == 'settings':
        memory_text = font.render("Memory: 1-9. Higher numbers save memory, lower numbers improve visual quality.", True, black)
        pcolor1_text = font.render("Press 'x' to change player 1 color.", True, black)
        pcolor2_text = font.render("Press 'n' to change player 2 color.", True, black)
        exit_text = font.render("Press 'v' to exit settings.", True, black)
        memory_rect = memory_text.get_rect(center = (width//2, height//2))
        pcolor1_rect = pcolor1_text.get_rect(center = (width//2, height//2 + 30))
        pcolor2_rect = pcolor2_text.get_rect(center = (width//2, height//2 + 60))
        exit_rect = exit_text.get_rect(center = (width//2, height//2 - 30))
        for i in range(1, 10):
            if keys[py.K_0 + i]:
                vsmem = i
        if keys[py.K_x]:
            p1_color = [random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]
        if keys[py.K_n]:
            p2_color = [random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)]
        if keys[py.K_v]:
            gamestate_1 = 'playing'
            gamestate_2 = 'playing'
    p1_screen.fill(sky)
    p2_screen.fill(sky)
    py.draw.rect(p1_screen, ground, (0, height // 2, width // 2, height // 2))
    py.draw.rect(p2_screen, ground, (0, height // 2, width // 2, height // 2))
    wall_distances_1 = raycast(p1_screen, p1_angle, p1_x, p1_y)
    wall_distances_2 = raycast(p2_screen, p2_angle, p2_x, p2_y)
    p1_score = render_coins(p1_screen, p1_x, p1_y, p1_angle, wall_distances_1, p1_score)
    p2_score = render_coins(p2_screen, p2_x, p2_y, p2_angle, wall_distances_2, p2_score)
    render_player(p1_screen, p1_x, p1_y, p1_angle, p2_x, p2_y, p2_color, wall_distances_1)
    render_player(p2_screen, p2_x, p2_y, p2_angle, p1_x, p1_y, p1_color, wall_distances_2)
    score1_text = font.render(f"Player 1 Score: {p1_score}", True, black)
    score2_text = font.render(f"Player 2 Score: {p2_score}", True, black)
    info_text = font.render("'r': Player 1 open shop  |  'b': Settings  |  'p': Player 2 open shop", True, black)
    info_rect = info_text.get_rect(center = (width//2, height - 50))
    if gamestate_1 == 'playing':
        p1_screen.blit(score1_text, (10, 10))
    elif gamestate_1 == 'shop':
        p1_screen.blit(shop_text1, (shop_rect1))
        p1_screen.blit(shop_text1_1, (shop_rect1_1))
        p1_screen.blit(shop_text1_2, (shop_rect1_2))
    if gamestate_2 == 'playing':
        p2_screen.blit(score2_text, (10, 10))
    elif gamestate_2 == 'shop':
        p2_screen.blit(shop_text2, (shop_rect2))
        p2_screen.blit(shop_text2_1, (shop_rect2_1))
        p2_screen.blit(shop_text2_2, (shop_rect2_2))
    screen.blit(p1_screen, (0, 0))
    screen.blit(p2_screen, (width//2, 0))
    screen.blit(info_text, info_rect)
    if gamestate_1 == 'menu':
        screen.blit(start_text, (stextrect))
    elif gamestate_1 == 'settings':
        screen.blit(memory_text, (memory_rect))
        screen.blit(pcolor1_text, (pcolor1_rect))
        screen.blit(pcolor2_text, (pcolor2_rect))
        screen.blit(exit_text, (exit_rect))
    py.draw.line(screen, black, (width//2, 0), (width//2, height), width=2)
    dt = min(clock.tick(45) / 1000, 0.05)
    py.display.update()

py.quit()
sys.exit()
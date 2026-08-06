import pygame as pg
from pygame.locals import *
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import socket


#HOST = "127.0.0.1"
#PORT = 8080

#s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
#s.connect((HOST, PORT))

pg.init()
screen = pg.display.set_mode()
clock = pg.time.Clock()

BASE_POS = (400, 1000)
FIXED_BLUE2_POS = (600, 1000)

def R(theta=0):
    return np.array([
        [math.cos(theta), -math.sin(theta)],
        [math.sin(theta), math.cos(theta)]
    ])

def pivot(pos, colour='red'):
    int_pos = (int(pos[0]), int(pos[1]))
    pg.draw.circle(screen, colour, int_pos, 30)
    pg.draw.circle(screen, 'white', int_pos, 20)

def vector(length, angle, pos, colour='red', thickness=30):
    angle_rad = math.radians(angle)
    l_vector = np.array([length, 0])
    d = np.array([pos[0], pos[1]])
    v = np.matmul(R(angle_rad), l_vector) + d
    x, y = v[0], v[1]
    pg.draw.line(screen, colour, pos, (x, y), thickness)
    pivot(pos, colour)
    pivot((x, y), colour)
    return x, y

def inverse_kinematics(x, y, base_x, base_y, L1, L2):
    x = x - base_x
    y = base_y - y
    d = math.sqrt(x**2 + y**2)
    max_reach = L1 + L2
    min_reach = abs(L1 - L2)

    if d > max_reach:
        scale = max_reach / d
        x *= scale; y *= scale; d = max_reach
    elif d < min_reach:
        if d == 0:
            x = min_reach; y = 0; d = min_reach
        else:
            scale = min_reach / d
            x *= scale; y *= scale; d = min_reach

    cos_theta2 = (d**2 - (L1**2 + L2**2)) / (2 * L1 * L2)
    cos_theta2 = max(-1.0, min(1.0, cos_theta2))
    theta2a = math.acos(cos_theta2)
    phi = math.atan2(y, x)
    cos_alpha = (L1**2 + d**2 - L2**2) / (2 * L1 * d)
    cos_alpha = max(-1.0, min(1.0, cos_alpha))
    alpha = math.acos(cos_alpha)

    return {
        "elbow_angle_deg": math.degrees(theta2a),
        "shoulder_up_deg": math.degrees(-(phi + alpha)),
        "shoulder_down_deg": math.degrees(-(phi - alpha))
    }

elbow_path = []

def draw_elbow_path(surface, path):
    if len(path) > 1:
        for p in path:
            pg.draw.circle(screen, (255, 255, 255), (int(p[0]), int(p[1])), 1)

def draw_ik_arm(end_eff, start, l1=300, l2=300):
    ang = inverse_kinematics(end_eff[0], end_eff[1], start[0], start[1], l1, l2)
    elbow_x, elbow_y = vector(angle=ang["shoulder_up_deg"], length=l1, pos=start, colour='green')
    vector(angle=(ang["shoulder_up_deg"] + ang["elbow_angle_deg"]), length=l2, pos=(elbow_x, elbow_y), colour='green')
    elbow_path.append((elbow_x, elbow_y))
    draw_elbow_path(screen, elbow_path)

def locate_point(x, y):
    a1 = inverse_kinematics(x, y, BASE_POS[0], BASE_POS[1], 200, 300)
    #angle1 = map_range(x)
    alink1 = vector(angle=a1['shoulder_up_deg'], length=200, pos=BASE_POS, colour='blue')
  
    a2 = inverse_kinematics(x, y, FIXED_BLUE2_POS[0], FIXED_BLUE2_POS[1], 200, 300)
    #angle2 = map_inverse_range(y)
    alink2 = vector(angle=(a2["shoulder_down_deg"]), length=200, pos=FIXED_BLUE2_POS, colour='blue')
    
    pg.draw.line(screen, 'white', alink1, alink2, 3)
    #pivot((mouse_x, mouse_y), 'red')
    
    draw_ik_arm(alink2, alink1)



def image_to_path(image_path, threshold=128):
    img = Image.open(image_path).convert("L")
    img = img.resize((300, 350))
    path = []
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y)) < threshold:
                path.append((300 + x, 650 + y))
    return path

def pixels_to_strokes(path, max_gap=3):
    remaining = set(path)
    strokes = []

    while remaining:
        current = remaining.pop()
        stroke = [current]

        while True:
            x, y = current
            nearest = None
            min_dist = float('inf')

            for dx in range(-max_gap, max_gap + 1):
                for dy in range(-max_gap, max_gap + 1):
                    neighbor = (x + dx, y + dy)
                    if neighbor in remaining:
                        dist = math.sqrt(dx**2 + dy**2)
                        if dist < min_dist:
                            min_dist = dist
                            nearest = neighbor

            if nearest is None:
                break

            remaining.remove(nearest)
            stroke.append(nearest)
            current = nearest

        strokes.append(stroke)

    return strokes



def text_to_path(text, position=(20, 20), font_size=80, canvas=(300, 650)):
    img = Image.new("RGB", canvas, "white")
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("/system/fonts/Roboto-Regular.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    draw.text(position, text, fill="black", font=font)
    
    path = []
    for y in range(img.height):
        for x in range(img.width):
            if img.getpixel((x, y)) != (255, 255, 255):
                arm_x = 300 + x
                arm_y = 650 + y
                path.append((arm_x, arm_y))
    
    return path


slider_states = {}

def slider(pos=None, y=None, length=570):
    if y is not None:
        screen_width = screen.get_width()
        start_x = (screen_width - length) // 2
        pos = (start_x, y)

    key = pos

    if key not in slider_states:
        slider_states[key] = {'knob_x': pos[0], 'dragging': False}

    mouse_pos = list(pg.mouse.get_pos())
    mouse_pressed = pg.mouse.get_pressed()[0]  # left mouse button
    endx = pos[0] + length
    line = pg.draw.line(screen, 'blue', pos, (endx, pos[1]), 20)

    if line.collidepoint(mouse_pos) and mouse_pressed:
        slider_states[key]['dragging'] = True

    if not mouse_pressed:
        slider_states[key]['dragging'] = False

    if slider_states[key]['dragging']:
        slider_states[key]['knob_x'] = max(pos[0], min(mouse_pos[0], endx))

    knob_x = slider_states[key]['knob_x']
    pivot((knob_x, pos[1]), 'blue')
    return ((knob_x - pos[0]) / length) * 180


#text_points = text_to_path('Hi')
raw_points = image_to_path('/storage/emulated/0/5bar_mechanism/img2.jpg')
print(f"Raw points: {len(raw_points)}")
strokes = pixels_to_strokes(raw_points)
print(f"Strokes: {len(strokes)}")
#mouse_x, mouse_y = 0, 0
stroke_idx = 0
point_idx = 0
current_point = (0, 0)
while True:
    for ev in pg.event.get():
        if ev.type == QUIT:
            pg.quit()
            exit()
        elif ev.type in (MOUSEBUTTONDOWN, MOUSEMOTION):
            mouse_x, mouse_y = ev.pos
    
    screen.fill('black')
    pivot((300, 650))
    pg.draw.circle(screen, 'red', BASE_POS, 200, 2)
    pg.draw.circle(screen, 'cyan', FIXED_BLUE2_POS, 200, 2)
    
    #servo1, servo2 = locate_point(mouse_x, mouse_y)
    
    #servo2 = (0 + 180) - servo2
    #msg = f"{servo1},{servo2}\n"
    #s.send(msg.encode())
    locate_point(current_point[0], current_point[1])
    if stroke_idx < len(strokes):
        current_point = strokes[stroke_idx][point_idx]
        
        point_idx += 1
        if point_idx >= len(strokes[stroke_idx]):
            stroke_idx += 1
            point_idx = 0

    clock.tick(20)
    pg.display.flip()
import pygame as pg
from pygame.locals import *
import math
import numpy as np

pg.init()
screen = pg.display.set_mode()
clock = pg.time.Clock()

# Both blue links now have stationary base positions
BASE_POS = (400, 1000)
FIXED_BLUE2_POS = (600, 1000) 

def R(theta=0):
    return np.array([
        [math.cos(theta), -math.sin(theta)],
        [math.sin(theta), math.cos(theta)]
    ])


def map_range(x):
    return 180 + (x - 1) * (270 - 180) / (100 - 1)
    
def map_inverse_range(x):
    # Maps 1->100 to 360->270
    return 360 + (x - 1) * (270 - 360) / (100 - 1)
    

def pivot(pos, colour='red'):
    int_pos = (int(pos[0]), int(pos[1]))
    pg.draw.circle(screen, colour, int_pos, 30)
    pg.draw.circle(screen, 'white', int_pos, 20)

def vector(length, angle, pos, colour='red', thickness = 30):
    angle_rad = math.radians(angle)
    l_vector = np.array([length, 0])
    d = np.array([pos[0], pos[1]])
    vector = np.matmul(R(angle_rad), l_vector) + d
    x = vector[0]
    y = vector[1]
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
        x *= scale
        y *= scale
        d = max_reach
    elif d < min_reach:
        if d == 0:
            x = min_reach
            y = 0
            d = min_reach
        else:
            scale = min_reach / d
            x *= scale
            y *= scale
            d = min_reach

    cos_theta2 = (d**2 - (L1**2 + L2**2)) / (2 * L1 * L2)
    cos_theta2 = max(-1.0, min(1.0, cos_theta2))
    theta2a = math.acos(cos_theta2)
    theta2b = -theta2a


    phi = math.atan2(y, x)
    
    cos_alpha = (L1**2 + d**2 - L2**2) / (2 * L1 * d)
    cos_alpha = max(-1.0, min(1.0, cos_alpha))
    alpha = math.acos(cos_alpha)

    shoulder_up = -(phi + alpha)
    shoulder_down = -(phi - alpha)
    elbow_up = theta2a

    return {
        "elbow_angle_deg": math.degrees(elbow_up),
        "shoulder_up_deg": math.degrees(shoulder_up),
        "shoulder_down_deg": math.degrees(shoulder_down)
    }

slider_states = {}
def slider(pos=None, y=None, length=570, current_input=(0,0)):
    if y is not None:
        screen_width = screen.get_width()
        start_x = (screen_width - length) // 2
        pos = (start_x, y)

    key = pos
    if key not in slider_states:
        slider_states[key] = {'knob_x': pos[0], 'dragging': False}

    input_x, input_y = current_input
    mouse_pressed = pg.mouse.get_pressed()[0]
    endx = pos[0] + length
    
    line = pg.draw.line(screen, 'blue', pos, (endx, pos[1]), 20)

    if line.collidepoint((input_x, input_y)) and mouse_pressed:
        slider_states[key]['dragging'] = True

    if not mouse_pressed:
        slider_states[key]['dragging'] = False

    if slider_states[key]['dragging']:
        slider_states[key]['knob_x'] = max(pos[0], min(input_x, endx))

    knob_x = slider_states[key]['knob_x']
    pivot((knob_x, pos[1]), 'blue')
    return ((knob_x - pos[0]) / length) * 360


# Global list to store the history of elbow coordinates
elbow_path = []
MAX_PATH_LENGTH = 250  # Limits trail length to prevent performance lag

def draw_elbow_path(surface, path, colour='yellow', thickness=4):
    """Draws a continuous line through all recorded elbow positions."""
    if len(path) > 1:
        # pygame.draw.lines requires integer tuples and a minimum of 2 points
        int_path = [(int(p[0]), int(p[1])) for p in path]
        pg.draw.lines(surface, colour, False, int_path, thickness)



def draw_ik_arm(end_eff, start, l1=300, l2=300):
      # 2. Compute the green arm IK angles based on where the blue links are pointing
      ang = inverse_kinematics(x=end_eff[0], y=end_eff[1], base_x=start[0], base_y=start[1], L1=l1, L2=l2)
  
      # 3. Draw the green arm links
      # link1 is the first segment, so its endpoint is the "elbow"
      elbow_x, elbow_y = vector(angle=ang["shoulder_up_deg"], length=l1, pos=start, colour='green')
      link2 = vector(angle=(ang["shoulder_up_deg"] + ang["elbow_angle_deg"]), length=l2, pos=(elbow_x, elbow_y), colour='green') 
  
      # 4. TRACKING LOGIC: Save the elbow's position and draw the trail
      elbow_path.append((elbow_x, elbow_y))
    
      # Keep the path length under control so it doesn't grow infinitely
      if len(elbow_path) > MAX_PATH_LENGTH:
          elbow_path.pop(0)
        
      draw_elbow_path(screen, elbow_path, colour='yellow', thickness=5)

  
def map_range(x):
    return 180 + (x - 1) * (270 - 180) / (100 - 1)
    
def map_inverse_range(x):
    # Maps 1->100 to 360->270
    return 360 + (x - 1) * (270 - 360) / (100 - 1)
    

def locate_point(x, y):
    a1 = inverse_kinematics(x, y, BASE_POS[0], BASE_POS[1], 200, 300)
    angle1 = map_range(x)
    alink1 = vector(angle=a1['shoulder_up_deg'], length=200, pos=BASE_POS, colour='blue')
  
    a2 = inverse_kinematics(x, y, FIXED_BLUE2_POS[0], FIXED_BLUE2_POS[1], 200, 300)
    angle2 = map_inverse_range(y)
    alink2 = vector(angle=(a2["shoulder_down_deg"]), length=200, pos=FIXED_BLUE2_POS, colour='blue')
    
    pg.draw.line(screen, 'white', alink1, alink2, 3)
    pivot((mouse_x, mouse_y), 'red')
    
    draw_ik_arm(alink2, alink1)
  
  
mouse_x, mouse_y = 0, 0
deltax = 5
deltay = 5
x = 0
y = 0
theta = 0
r = 450

while True:
    for ev in pg.event.get():
        if ev.type == QUIT:
            pg.quit()
            exit()
        elif ev.type in (MOUSEBUTTONDOWN, MOUSEMOTION):
            mouse_x, mouse_y = ev.pos
      
    screen.fill('black')
    
    pg.draw.circle(screen, 'red', BASE_POS, 200, 2)
    pg.draw.circle(screen, 'red', (mouse_x, mouse_y), 300, 2)

    pg.draw.circle(screen, 'cyan', FIXED_BLUE2_POS, 200, 2)
    pg.draw.circle(screen, 'cyan', (mouse_x, mouse_y), 300, 2)
    
    theta += math.radians(1)
    
    circle_x = (r * math.cos(theta)) + BASE_POS[0] + 100
    circle_y = (r * math.sin(theta)) + BASE_POS[1]
    locate_point(circle_x, circle_y)       
    
    clock.tick(60)
    pg.display.flip()

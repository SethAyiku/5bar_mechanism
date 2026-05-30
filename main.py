import pygame as pg
from pygame.locals import *
import math
import numpy as np

pg.init()
screen = pg.display.set_mode()
clock = pg.time.Clock()

BASE_POS = (300, 1000)

def R(theta=0):
  return np.array([
      [math.cos(theta), -math.sin(theta)],
      [math.sin(theta), math.cos(theta)]
  ])


def pivot (pos, colour='red'):
  circle = pg.draw.circle(screen, colour, pos, 30)
  small_circle = pg.draw.circle(screen, 'white', pos, 20)
  


def vector(length, angle, pos, colour = 'red', thickness = 30):
  angle_rad = math.radians(angle)
  l_vector = np.array([length, 0])
  d = np.array([pos[0], pos[1]])
  vector = np.matmul(R(angle_rad), l_vector) + d
  x = vector[0]
  y = vector[1]
  line = pg.draw.line(screen, colour, pos, (x, y), thickness)
  pivot(pos, colour)
  pivot((x, y), colour)
  return x, y


def avector(vector, d):
  l = np.array(vector)
  d = np.array(d)
  v = l - d


def get_pointer_angle(start_pos):
  #mouse_pressed = pg.mouse.get_pressed()
  mouse_pos = pg.mouse.get_pos()
  return math.degrees(math.atan2(mouse_pos[1] - start_pos[1], mouse_pos[0]- start_pos[0]))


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
    return ((knob_x - pos[0]) / length) * 360


while True:
  for ev in pg.event.get():
    if ev.type == QUIT:
      pg.quit()
  screen.fill('black')
  
  angle = slider(y=1700)
  link1 = vector(angle=angle, length=300, pos=BASE_POS, colour='green')
  
  angle2 = slider(y=1900)
  link2 = vector(angle=(angle + angle2), length=300, pos=link1, colour='green')
  
  angle3 = slider(y=2100)
  vector(angle=(angle + angle2 + angle3), length=300, pos=link2, colour='green')
  
  clock.tick(60)
  pg.display.flip()
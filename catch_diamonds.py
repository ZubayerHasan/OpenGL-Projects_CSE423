import random
import sys
import time

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

BUTTON_Y_MIN = 550
BUTTON_Y_MAX = 590

RESTART_X_MIN = 20
RESTART_X_MAX = 100

PLAYPAUSE_X_MIN = 360
PLAYPAUSE_X_MAX = 440

EXIT_X_MIN = 700
EXIT_X_MAX = 780


def random_bright_color():
	return (
		random.uniform(0.55, 1.0),
		random.uniform(0.55, 1.0),
		random.uniform(0.55, 1.0),
	)


def make_diamond():
	size = 15
	return {
		"cx": random.randint(size + 20, WINDOW_WIDTH - size - 20),
		"cy": WINDOW_HEIGHT - 70,
		"size": size,
		"color": random_bright_color(),
		"velocity": 140.0,
		"acceleration": 16.0,
	}


game = {
	"score": 0,
	"game_over": False,
	"paused": False,
	"cheat_mode": False,
	"diamond": make_diamond(),
	"catcher": {
		"cx": WINDOW_WIDTH // 2,
		"y": 40,
		"width": 140,
		"height": 28,
		"color": (1.0, 1.0, 1.0),
		"speed": 320.0,
	},
	"last_time": time.time(),
}

CURRENT_DRAW_ZONE = 0


def convertToZone0(x, y, zone):
	if zone == 0:
		return x, y
	if zone == 1:
		return y, x
	if zone == 2:
		return y, -x
	if zone == 3:
		return -x, y
	if zone == 4:
		return -x, -y
	if zone == 5:
		return -y, -x
	if zone == 6:
		return -y, x
	return x, -y


def convertFromZone0(x, y, zone):
	if zone == 0:
		return x, y
	if zone == 1:
		return y, x
	if zone == 2:
		return -y, x
	if zone == 3:
		return -x, y
	if zone == 4:
		return -x, -y
	if zone == 5:
		return -y, -x
	if zone == 6:
		return y, -x
	return x, -y


def findZone(x1, y1, x2, y2):
	dx = x2 - x1
	dy = y2 - y1

	if dx >= 0 and dy >= 0:
		if abs(dx) >= abs(dy):
			return 0
		return 1
	if dx < 0 and dy >= 0:
		if abs(dx) < abs(dy):
			return 2
		return 3
	if dx < 0 and dy < 0:
		if abs(dx) >= abs(dy):
			return 4
		return 5
	if abs(dx) < abs(dy):
		return 6
	return 7


def drawLineZone0(x1, y1, x2, y2):
	dx = x2 - x1
	dy = y2 - y1

	d = 2 * dy - dx
	incE = 2 * dy
	incNE = 2 * (dy - dx)
	y = y1

	glBegin(GL_POINTS)
	for x in range(x1, x2 + 1):
		px, py = convertFromZone0(x, y, CURRENT_DRAW_ZONE)
		glVertex2f(px, py)
		if d > 0:
			d += incNE
			y += 1
		else:
			d += incE
	glEnd()


def drawLine(x1, y1, x2, y2):
	global CURRENT_DRAW_ZONE

	x1 = int(round(x1))
	y1 = int(round(y1))
	x2 = int(round(x2))
	y2 = int(round(y2))

	if x1 == x2 and y1 == y2:
		glBegin(GL_POINTS)
		glVertex2f(x1, y1)
		glEnd()
		return

	zone = findZone(x1, y1, x2, y2)
	zx1, zy1 = convertToZone0(x1, y1, zone)
	zx2, zy2 = convertToZone0(x2, y2, zone)

	if zx1 > zx2:
		zx1, zx2 = zx2, zx1
		zy1, zy2 = zy2, zy1

	CURRENT_DRAW_ZONE = zone
	drawLineZone0(zx1, zy1, zx2, zy2)


def drawDiamond(cx, cy, size, r, g, b):
	glColor3f(r, g, b)
	drawLine(cx, cy + size, cx + size, cy)
	drawLine(cx + size, cy, cx, cy - size)
	drawLine(cx, cy - size, cx - size, cy)
	drawLine(cx - size, cy, cx, cy + size)


def drawCatcher(cx, y, width, r, g, b):
	h = game["catcher"]["height"]
	top_half = width * 0.50
	bottom_half = width * 0.30

	x1, y1 = cx - bottom_half, y
	x2, y2 = cx + bottom_half, y
	x3, y3 = cx + top_half, y + h
	x4, y4 = cx - top_half, y + h

	glColor3f(r, g, b)
	drawLine(x1, y1, x2, y2)
	drawLine(x2, y2, x3, y3)
	drawLine(x3, y3, x4, y4)
	drawLine(x4, y4, x1, y1)


def drawButtons():
	glColor3f(0.0, 0.95, 0.85)
	drawLine(90, 570, 35, 570)
	drawLine(35, 570, 55, 585)
	drawLine(35, 570, 55, 555)

	glColor3f(1.0, 0.75, 0.1)
	if game["paused"]:
		drawLine(375, 555, 425, 570)
		drawLine(375, 585, 425, 570)
		drawLine(375, 555, 375, 585)
	else:
		drawLine(385, 555, 385, 585)
		drawLine(415, 555, 415, 585)

	glColor3f(1.0, 0.15, 0.15)
	drawLine(710, 555, 770, 585)
	drawLine(710, 585, 770, 555)

#catcher er boundary
def get_catcher_aabb():
	cx = game["catcher"]["cx"]
	y = game["catcher"]["y"]
	width= game["catcher"]["width"]
	h = game["catcher"]["height"]
	return(cx-width * 0.5, y, cx+width * 0.5, y+h)


def get_diamond_aabb():
	d = game["diamond"]
	size = d["size"]
	return (d["cx"]-size, d["cy"]-size, d["cx"]+size, d["cy"]+size)

#collison detection between catcher and diamond ekhane  
def overlaps(a, b):
	ax1, ay1, ax2, ay2 = a
	bx1, by1, bx2, by2 = b
	return not (ax2<bx1 or ax1>bx2 or ay2<by1 or ay1>by2)


def spawn_new_diamond():
	game["diamond"] = make_diamond()


def reset_game():
	game["score"] = 0
	game["game_over"] = False
	game["paused"] = False
	game["cheat_mode"] = False
	game["catcher"]["cx"] = WINDOW_WIDTH // 2
	game["catcher"]["color"] = (1.0, 1.0, 1.0)
	spawn_new_diamond()
	game["last_time"] = time.time()
	print("Starting Over")



def display():
	glClear(GL_COLOR_BUFFER_BIT)
	glPointSize(2.0)
	glLoadIdentity()
	drawButtons()


	if not game["game_over"]:
		d = game["diamond"]
		r, g, b = d["color"]
		drawDiamond(d["cx"], d["cy"], d["size"], r, g, b)

	cr, cg, cb = game["catcher"]["color"]
	drawCatcher(game["catcher"]["cx"], game["catcher"]["y"], game["catcher"]["width"], cr, cg, cb)
	glFlush()


def keyboard(key, x, y):
	if key == b"c":
		if not game["game_over"]:
			game["cheat_mode"] = not game["cheat_mode"]
	glutPostRedisplay()



#carcher er position ke window er boundary er modhye rakhte hobe tai clamp_catcher function ta use kora  
def clamp_catcher():
	half = game["catcher"]["width"] * 0.5
	game["catcher"]["cx"] = max(half, min(WINDOW_WIDTH - half, game["catcher"]["cx"]))




def specialKeys(key, x, y):
	if game["paused"] or game["game_over"]:
		return

	step = 24
	if key == GLUT_KEY_LEFT:
		game["catcher"]["cx"] -= step
	elif key == GLUT_KEY_RIGHT:
		game["catcher"]["cx"] += step


	clamp_catcher()
	glutPostRedisplay()




def click_in_rect(mx, my, x_min, x_max, y_min, y_max):
	return x_min <= mx <= x_max and y_min <= my <= y_max



def mouseClick(button, state, x, y):
	if button != GLUT_LEFT_BUTTON or state != GLUT_DOWN:
		return
	mx = x
	my = WINDOW_HEIGHT - y

	if click_in_rect(mx, my, RESTART_X_MIN, RESTART_X_MAX, BUTTON_Y_MIN, BUTTON_Y_MAX):
		reset_game()
	elif click_in_rect(mx, my, PLAYPAUSE_X_MIN, PLAYPAUSE_X_MAX, BUTTON_Y_MIN, BUTTON_Y_MAX):
		if not game["game_over"]:
			game["paused"] = not game["paused"]
			game["last_time"] = time.time()
	elif click_in_rect(mx, my, EXIT_X_MIN, EXIT_X_MAX, BUTTON_Y_MIN, BUTTON_Y_MAX):
		print(f"Goodbye. Score: {game['score']}")
		glutLeaveMainLoop()

	glutPostRedisplay()


def timer(value):
	now = time.time()
	dt = now - game["last_time"]
	game["last_time"] = now

	if not game["paused"] and not game["game_over"]:

		if game["cheat_mode"]:
			target_x = game["diamond"]["cx"]
			diff = target_x - game["catcher"]["cx"]

			#catcher auto move er reason      
			max_step = game["catcher"]["speed"] * dt
			if abs(diff) <= max_step:
				game["catcher"]["cx"] = target_x
			else:
				game["catcher"]["cx"] += max_step if diff > 0 else -max_step
			clamp_catcher()



#v=u+at formula used here 
		game["diamond"]["velocity"] += game["diamond"]["acceleration"] * dt
		game["diamond"]["cy"] -= game["diamond"]["velocity"] * dt


		if overlaps(get_diamond_aabb(), get_catcher_aabb()):
			game["score"] += 1
			print(f"Score: {game['score']}")
			spawn_new_diamond()


		if not game["game_over"] and game["diamond"]["cy"] - game["diamond"]["size"] <= 0:
			game["game_over"] = True
			game["catcher"]["color"] = (1.0, 0.0, 0.0)
			print(f"Game Over. Score: {game['score']}")



	glutPostRedisplay()
	glutTimerFunc(16, timer, 0)


def main():
	glutInit(sys.argv)
	glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB)
	glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
	glutCreateWindow(b"Catch the Diamonds")
	glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)
	glMatrixMode(GL_PROJECTION)
	glLoadIdentity()
	gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
	glMatrixMode(GL_MODELVIEW)
	glLoadIdentity()
	glutDisplayFunc(display)
	glutKeyboardFunc(keyboard)
	glutSpecialFunc(specialKeys)
	glutMouseFunc(mouseClick)
	glutTimerFunc(16, timer, 0)
	glutMainLoop()


if __name__ == "__main__":
	main()



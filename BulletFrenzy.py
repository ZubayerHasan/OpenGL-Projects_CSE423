from OpenGL.GL   import *
from OpenGL.GLUT import *
from OpenGL.GLU  import *
import math
import random

GRID_LENGTH  = 600     
GRID_DIVS    = 12      
WALL_HEIGHT  = 80      

PLAYER_SPEED = 8       
TURN_SPEED   = 5        
BULLET_SPEED = 22       
NUM_ENEMIES  = 5        
ENEMY_SPEED  = 2.0      
B_HIT_DIST   = 38       
E_TOUCH_DIST = 50       
HIT_COOLDOWN = 60       

MISS_LIMIT   = 10       
INIT_LIVES   = 5        

FOV_Y        = 70       

#Camera state

cam_orbit = 45.0        
cam_h     = 600.0       
cam_dist  = 900.0       
fp_mode   = False       

#Player state

px      = 0.0           
py      = 0.0           
p_ang   = 90.0          
p_lives = INIT_LIVES
p_lie   = 0.0  

bullets = []

enemies = []
pulse_t = 0             

#Game state
score          = 0
bullets_missed = 0
game_over      = False
cheat_mode     = False  
cheat_vision   = False  
frame_cnt      = 0


#Utility

def dist2d(ax, ay, bx, by):
    return math.sqrt((ax - bx) ** 2 + (ay - by) ** 2)


def spawn_enemy():

    side = random.randint(0, 3)
    r    = GRID_LENGTH - 60
    if   side == 0: return [random.uniform(-r,  r),  r, 0]
    elif side == 1: return [random.uniform(-r,  r), -r, 0]
    elif side == 2: return [ r, random.uniform(-r,  r), 0]
    else:           return [-r, random.uniform(-r,  r), 0]


def fire_bullet():

    rad = math.radians(p_ang)
    bx  = px + 48 * math.cos(rad)
    by  = py + 48 * math.sin(rad)
    bullets.append([bx, by, 35.0,
                    BULLET_SPEED * math.cos(rad),
                    BULLET_SPEED * math.sin(rad)])


def reset_game():
  
    global px, py, p_ang, p_lives, p_lie
    global score, bullets_missed, game_over
    global cheat_mode, cheat_vision, fp_mode
    global bullets, enemies, frame_cnt, pulse_t

    px = py        = 0.0
    p_ang          = 90.0
    p_lives        = INIT_LIVES
    p_lie          = 0.0
    score          = 0
    bullets_missed = 0
    game_over      = False
    cheat_mode     = False
    cheat_vision   = False
    fp_mode        = False
    frame_cnt      = 0
    pulse_t        = 0
    bullets        = []
    enemies        = [spawn_enemy() for _ in range(NUM_ENEMIES)]




def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    # Set up an orthographic projection that matches window coordinates
    gluOrtho2D(0, 1000, 0, 800)   # left, right, bottom, top
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    # Draw text at (x, y) in screen coordinates
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    # Restore original projection and modelview matrices
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


#Draw: floor grid 


def draw_grid():
    cell = (2.0 * GRID_LENGTH) / GRID_DIVS
    glBegin(GL_QUADS)
    for i in range(GRID_DIVS):
        for j in range(GRID_DIVS):
            x0 = -GRID_LENGTH + i * cell
            y0 = -GRID_LENGTH + j * cell
            x1 = x0 + cell
            y1 = y0 + cell
            if (i + j) % 2 == 0:
                glColor3f(0.70, 0.50, 0.95)  
            else:
                glColor3f(1.00, 1.00, 1.00)   
            glVertex3f(x0, y0, 0)
            glVertex3f(x1, y0, 0)
            glVertex3f(x1, y1, 0)
            glVertex3f(x0, y1, 0)
    glEnd()


def draw_walls():
    g = GRID_LENGTH
    h = WALL_HEIGHT
    glBegin(GL_QUADS)

    glColor3f(0.10, 0.20, 0.90)     
    glVertex3f(-g,  g, 0); glVertex3f( g,  g, 0)
    glVertex3f( g,  g, h); glVertex3f(-g,  g, h)

    glColor3f(0.10, 0.80, 0.20)         
    glVertex3f(-g, -g, 0); glVertex3f( g, -g, 0)
    glVertex3f( g, -g, h); glVertex3f(-g, -g, h)

    glColor3f(0.00, 0.85, 0.85)         
    glVertex3f( g, -g, 0); glVertex3f( g,  g, 0)
    glVertex3f( g,  g, h); glVertex3f( g, -g, h)

    glColor3f(0.00, 0.85, 0.85)          
    glVertex3f(-g, -g, 0); glVertex3f(-g,  g, 0)
    glVertex3f(-g,  g, h); glVertex3f(-g, -g, h)

    glEnd()


def draw_player():
    global p_lie

    glPushMatrix()
    glTranslatef(px, py, 0)
    glRotatef(p_ang, 0, 0, 1)           

    if game_over:
        if p_lie < 90:
            p_lie += 1.5                 
        glRotatef(p_lie, 0, 1, 0)       

  
    glColor3f(0.12, 0.12, 0.60)
    glPushMatrix()
    glTranslatef(0, -10, 0)
    gluCylinder(gluNewQuadric(), 7, 7, 30, 8, 2)
    glPopMatrix()

    
    glPushMatrix()
    glTranslatef(0, 10, 0)
    gluCylinder(gluNewQuadric(), 7, 7, 30, 8, 2)
    glPopMatrix()

   
    glColor3f(0.15, 0.42, 0.15)
    glPushMatrix()
    glTranslatef(0, 0, 30)
    gluCylinder(gluNewQuadric(), 16, 11, 38, 10, 4)
    glPopMatrix()

    glColor3f(0.88, 0.70, 0.50)
    glPushMatrix()
    glTranslatef(0, 0, 82)
    gluSphere(gluNewQuadric(), 15, 12, 12)
    glPopMatrix()

    glColor3f(0.15, 0.42, 0.15)
    glPushMatrix()
    glTranslatef(0, -17, 56)
    glRotatef(-90, 1, 0, 0)             
    gluCylinder(gluNewQuadric(), 6, 5, 30, 8, 2)
    glPopMatrix()

  
    glPushMatrix()
    glTranslatef(0, 17, 56)
    glRotatef(90, 1, 0, 0)           
    gluCylinder(gluNewQuadric(), 6, 5, 30, 8, 2)
    glPopMatrix()

   
    glColor3f(0.20, 0.20, 0.20)
    glPushMatrix()
    glTranslatef(26, 0, 50)             
    glScalef(3.5, 0.55, 0.55)          
    glutSolidCube(14)
    glPopMatrix()

    glPopMatrix()                        


def draw_enemies():
    pulse = 1.0 + 0.18 * math.sin(math.radians(pulse_t))
    for e in enemies:
        glPushMatrix()
        glTranslatef(e[0], e[1], 0)
        glScalef(pulse, pulse, pulse)

        glColor3f(0.90, 0.10, 0.10)     
        glPushMatrix()
        glTranslatef(0, 0, 24)
        gluSphere(gluNewQuadric(), 22, 12, 12)
        glPopMatrix()

        glColor3f(0.08, 0.08, 0.08) 
        glPushMatrix()
        glTranslatef(0, 0, 54)
        gluSphere(gluNewQuadric(), 11, 10, 10)
        glPopMatrix()

        glPopMatrix()

def draw_bullets():
    glColor3f(1.0, 1.0, 0.0)
    for b in bullets:
        glPushMatrix()
        glTranslatef(b[0], b[1], b[2])
        glutSolidCube(10)
        glPopMatrix()

def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(FOV_Y, 1.25, 1.0, 3000.0)   # aspect 1.25 = 1000/800
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if fp_mode and not game_over:
        rad = math.radians(p_ang)
        ex = px - 30 * math.cos(rad)
        ey = py - 30 * math.sin(rad)
        ez = 110.0                           

        gluLookAt(ex, ey, ez,
                  px + math.cos(rad) * 300,
                  py + math.sin(rad) * 300,
                  60.0,
                  0, 0, 1)                   
    else:
        rad = math.radians(cam_orbit)
        cx  = cam_dist * math.cos(rad)
        cy  = cam_dist * math.sin(rad)
        gluLookAt(cx, cy, cam_h,
                  0,  0,  0,
                  0,  0,  1)            


def keyboardListener(key, x, y):
    global px, py, p_ang, game_over
    global cheat_mode, cheat_vision, fp_mode


    if key == b'r':
        reset_game()
        glutPostRedisplay()
        return

    if game_over:
        return   

   
    if key == b'w':
        rad = math.radians(p_ang)
        nx  = px + PLAYER_SPEED * math.cos(rad)
        ny  = py + PLAYER_SPEED * math.sin(rad)
        if abs(nx) < GRID_LENGTH - 20: px = nx
        if abs(ny) < GRID_LENGTH - 20: py = ny

    elif key == b's':
        rad = math.radians(p_ang)
        nx  = px - PLAYER_SPEED * math.cos(rad)
        ny  = py - PLAYER_SPEED * math.sin(rad)
        if abs(nx) < GRID_LENGTH - 20: px = nx
        if abs(ny) < GRID_LENGTH - 20: py = ny

  
    elif key == b'a':
        p_ang = (p_ang + TURN_SPEED) % 360
    elif key == b'd':
        p_ang = (p_ang - TURN_SPEED) % 360
    elif key == b'c':
        cheat_mode = not cheat_mode
        if not cheat_mode:
            cheat_vision = False         
            fp_mode      = False         
    elif key == b'v':
        if cheat_mode:
            cheat_vision = not cheat_vision
            if cheat_vision:
                fp_mode = True           
            else:
                fp_mode = False         

    glutPostRedisplay()

def specialKeyListener(key, x, y):
    global cam_orbit, cam_h

    if key == GLUT_KEY_UP:
        cam_h = min(cam_h + 25, 1400)
    elif key == GLUT_KEY_DOWN:
        cam_h = max(cam_h - 25, 60)
    elif key == GLUT_KEY_LEFT:
        cam_orbit = (cam_orbit - 3) % 360
    elif key == GLUT_KEY_RIGHT:
        cam_orbit = (cam_orbit + 3) % 360

    glutPostRedisplay()


def mouseListener(button, state, x, y):
    global fp_mode

    if game_over:
        return


    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        fire_bullet()

    elif button == GLUT_RIGHT_BUTTON and state == GLUT_DOWN:
        fp_mode = not fp_mode
        glutPostRedisplay()

def idle():
    global bullets, enemies, score, bullets_missed, game_over
    global p_lives, pulse_t, frame_cnt, p_ang

    if game_over:
        glutPostRedisplay()   
        return

    frame_cnt += 1
    pulse_t    = (pulse_t + 3) % 360   


    next_bullets = []
    for b in bullets:
        b[0] += b[3]   
        b[1] += b[4]  
    
        if abs(b[0]) > GRID_LENGTH or abs(b[1]) > GRID_LENGTH:
            bullets_missed += 1
            if bullets_missed >= MISS_LIMIT:
                game_over = True
            continue  

    
        hit = False
        for i, e in enumerate(enemies):
            if dist2d(b[0], b[1], e[0], e[1]) < B_HIT_DIST:
                enemies[i] = spawn_enemy()  
                score      += 10
                hit         = True
                break

        if not hit:
            next_bullets.append(b)

    bullets = next_bullets


    for e in enemies:
        d = dist2d(px, py, e[0], e[1])
        if d > 0:
            e[0] += ENEMY_SPEED * (px - e[0]) / d
            e[1] += ENEMY_SPEED * (py - e[1]) / d

    
        d_new = dist2d(px, py, e[0], e[1])
        if d_new < E_TOUCH_DIST and e[2] <= 0:
            p_lives -= 1
            e[2]     = HIT_COOLDOWN          
            if d_new > 0:
                push  = E_TOUCH_DIST * 2.5
                e[0] += push * (e[0] - px) / d_new
                e[1] += push * (e[1] - py) / d_new
            else:
                e[0]  += 120                
            if p_lives <= 0:
                game_over = True
        elif e[2] > 0:
            e[2] -= 1                     

    if cheat_mode:
        p_ang = (p_ang + 3) % 360   
        for e in enemies:
            enemy_ang = math.degrees(math.atan2(e[1] - py, e[0] - px)) % 360
            diff      = abs(p_ang - enemy_ang)
            if diff > 180:
                diff = 360 - diff
            if diff < 7 and frame_cnt % 4 == 0:
                fire_bullet()
                break                    

    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    setupCamera()
    draw_grid()
    draw_walls()
    draw_player()
    draw_enemies()
    draw_bullets()
    draw_text(10, 775, f"Player Life Remaining: {p_lives}")
    draw_text(10, 750, f"Game Score: {score}")
    draw_text(10, 725, f"Player Bullet Missed: {bullets_missed}")

    cam_label = "First-Person" if fp_mode else "Third-Person"
    draw_text(10, 700, f"Camera: {cam_label}")

    if cheat_mode:
        draw_text(10, 675, "CHEAT MODE ON")
    if cheat_vision:
        draw_text(10, 650, "Cheat Vision ON")

    draw_text(10, 18, "WASD: move/turn  |  LMB: fire  |  Arrows: camera  |  C: cheat  |  V: vision  |  R: restart")
    if game_over:
        draw_text(370, 450, "GAME  OVER")
        draw_text(340, 420, f"Final Score        : {score}")
        draw_text(340, 395, f"Life Remaining     : {p_lives}")
        draw_text(340, 370, f"Bullets Missed     : {bullets_missed}")
        draw_text(310, 340, "Press  R  to  Restart")

    glutSwapBuffers()



def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - CSE 423 Assignment 3")

    glEnable(GL_DEPTH_TEST)     
    reset_game()                    

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)                

    glutMainLoop()


if __name__ == "__main__":
    main()

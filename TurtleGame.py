"""
터틀 먹이 먹기 게임
- 방향키로 거북이를 움직인다 (누른 방향으로 계속 이동)
- 초록 먹이를 먹으면 +1점, 먹을 때마다 장애물이 1개씩 늘어난다
- 빨간 장애물은 화면 안을 돌아다니며 벽에 닿으면 튕긴다
- 빨간 장애물에 닿으면 목숨 -1, 목숨 3개가 모두 없어지면 게임 종료
- 게임 종료 후 스페이스바를 누르면 다시 시작
"""

import random
import turtle

# ---------------- 설정값 ----------------
WIDTH, HEIGHT = 600, 600      # 화면 크기
LIMIT = 270                   # 거북이가 움직일 수 있는 범위 (-270 ~ 270)
SPEED = 4                     # 한 프레임에 움직이는 거리
START_OBSTACLES = 5           # 시작할 때 장애물 개수
OBSTACLE_SPEED = 2            # 장애물이 한 프레임에 움직이는 최대 거리
MAX_LIVES = 3                 # 목숨 개수
HIT_DISTANCE = 20             # 이 거리 안으로 들어오면 닿은 것으로 판정
SAFE_DISTANCE = 80            # 먹이/장애물이 플레이어 근처에 생기지 않게 하는 거리
FRAME_MS = 20                 # 화면 갱신 간격(ms)

# ---------------- 화면 ----------------
screen = turtle.Screen()
screen.setup(WIDTH, HEIGHT)
screen.title("터틀 먹이 먹기 게임")
screen.bgcolor("black")
screen.tracer(0)    # 화면을 직접 갱신해서 깜빡이지 않게 한다

# ---------------- 플레이어 ----------------
player = turtle.Turtle()
player.shape("turtle")
player.color("white")
player.penup()

# ---------------- 먹이 ----------------
food = turtle.Turtle()
food.shape("circle")
food.color("lime")
food.penup()

# ---------------- 점수판 ----------------
pen = turtle.Turtle()
pen.hideturtle()
pen.penup()

# ---------------- 게임 변수 ----------------
score = 0
lives = MAX_LIVES
playing = True    # 게임이 진행 중이면 True
obstacles = []    # 장애물 거북이를 담는 리스트
dx_list = []      # 장애물마다 x 방향으로 움직이는 거리
dy_list = []      # 장애물마다 y 방향으로 움직이는 거리


# 거북이 t를 플레이어와 떨어진 무작위 위치로 옮긴다
def move_random(t):
    x = random.randint(-LIMIT + 20, LIMIT - 20)
    y = random.randint(-LIMIT + 20, LIMIT - 50)
    while player.distance(x, y) < SAFE_DISTANCE:
        x = random.randint(-LIMIT + 20, LIMIT - 20)
        y = random.randint(-LIMIT + 20, LIMIT - 50)
    t.goto(x, y)


# 장애물을 1개 만든다
def make_obstacle():
    ob = turtle.Turtle()
    ob.shape("square")
    ob.color("red")
    ob.penup()
    move_random(ob)
    obstacles.append(ob)
    dx_list.append(random.randint(1, OBSTACLE_SPEED) * random.choice([-1, 1]))
    dy_list.append(random.randint(1, OBSTACLE_SPEED) * random.choice([-1, 1]))


# 점수와 목숨을 화면 위쪽에 쓴다
def show_score():
    pen.clear()
    pen.color("white")
    pen.goto(0, HEIGHT // 2 - 40)
    pen.write("점수: " + str(score) + "    목숨: " + str(lives),
              align="center", font=("Arial", 16, "bold"))


# 방향키를 누르면 거북이의 방향을 바꾼다
def go_up():
    player.setheading(90)


def go_down():
    player.setheading(270)


def go_left():
    player.setheading(180)


def go_right():
    player.setheading(0)


# 게임을 처음 상태로 만들고 시작한다
def start_game():
    global score, lives, playing

    # 이전 게임의 장애물을 모두 지운다
    for ob in obstacles:
        ob.hideturtle()
    obstacles.clear()
    dx_list.clear()
    dy_list.clear()

    score = 0
    lives = MAX_LIVES
    playing = True

    player.goto(0, 0)
    player.setheading(0)
    move_random(food)
    for i in range(START_OBSTACLES):
        make_obstacle()
    show_score()
    play()


# 게임이 끝난 뒤 스페이스바를 누르면 다시 시작한다
def restart():
    if not playing:
        start_game()


# 게임을 진행하는 함수 (FRAME_MS마다 반복해서 실행된다)
def play():
    global score, lives, playing

    # 플레이어 이동
    player.forward(SPEED)

    # 화면 밖으로 나가지 못하게 한다
    if player.xcor() > LIMIT:
        player.setx(LIMIT)
    if player.xcor() < -LIMIT:
        player.setx(-LIMIT)
    if player.ycor() > LIMIT:
        player.sety(LIMIT)
    if player.ycor() < -LIMIT:
        player.sety(-LIMIT)

    # 먹이를 먹으면 점수가 오르고 장애물이 1개 늘어난다
    if player.distance(food) < HIT_DISTANCE:
        score = score + 1
        move_random(food)
        make_obstacle()
        show_score()

    # 장애물을 하나씩 움직인다
    for i in range(len(obstacles)):
        ob = obstacles[i]
        ob.goto(ob.xcor() + dx_list[i], ob.ycor() + dy_list[i])

        # 벽에 닿으면 반대 방향으로 튕긴다 (위쪽은 점수판 자리를 비워 둔다)
        if ob.xcor() > LIMIT or ob.xcor() < -LIMIT:
            dx_list[i] = -dx_list[i]
        if ob.ycor() > LIMIT - 40 or ob.ycor() < -LIMIT:
            dy_list[i] = -dy_list[i]

        # 장애물에 닿으면 목숨이 줄고, 그 장애물은 다른 곳으로 옮긴다
        if player.distance(ob) < HIT_DISTANCE:
            lives = lives - 1
            move_random(ob)
            show_score()

    screen.update()

    # 목숨이 남아 있으면 계속하고, 없으면 게임을 끝낸다
    if lives > 0:
        screen.ontimer(play, FRAME_MS)
    else:
        playing = False
        pen.goto(0, -20)
        pen.color("yellow")
        pen.write("GAME OVER\n스페이스바: 다시 시작",
                  align="center", font=("Arial", 22, "bold"))
        screen.update()


# ---------------- 키 입력 ----------------
screen.listen()
screen.onkeypress(go_up, "Up")
screen.onkeypress(go_down, "Down")
screen.onkeypress(go_left, "Left")
screen.onkeypress(go_right, "Right")
screen.onkeypress(restart, "space")

# ---------------- 게임 시작 ----------------
start_game()
screen.mainloop()

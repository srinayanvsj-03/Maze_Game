import pygame
import random

pygame.init()

# WINDOW SETTINGS
WIDTH = 1180
HEIGHT = 700
TILE = 45
MAP_X = 30
MAP_Y = 145
PANEL_X = 735
PANEL_Y = 35
PANEL_WIDTH = 420
PANEL_HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("MAZEBOUND: The Monster Hunter")
clock = pygame.time.Clock()

big_font = pygame.font.SysFont("arial", 38, bold=True)
medium_font = pygame.font.SysFont("arial", 25, bold=True)
normal_font = pygame.font.SysFont("arial", 20)
small_font = pygame.font.SysFont("arial", 16)

WHITE = (245, 245, 245)
BLACK = (10, 10, 15)
DARK_PANEL = (15, 17, 23)
GOLD = (245, 190, 65)
GREEN = (70, 205, 125)
RED = (225, 75, 75)
BLUE = (80, 175, 245)

# MAZE MAP
maze = [
    "###############",
    "#.....#.......#",
    "#.###.#.#####.#",
    "#...#...#.....#",
    "###.###.#.###.#",
    "#...#...#...#.#",
    "#.###.#####.#.#",
    "#.....#.....#.#",
    "#.###.#.###.#.#",
    "#.............#",
    "###############"
]

ROWS = len(maze)
COLS = len(maze[0])

START = (1, 1)
EXIT = (13, 9)
previous_exit = None

MONSTER_ORDER = [
    "Goblin", "Skeleton", "Orc",
    "Dragon", "Dark Beast", "Mimic"
]

# LOAD HUNTER IMAGE
hunter_image = None

try:
    hunter_image = pygame.image.load("hunter.png").convert_alpha()
    hunter_image = pygame.transform.smoothscale(hunter_image, (42, 52))
except (pygame.error, FileNotFoundError):
    print("hunter.png was not found. Using the built-in hunter drawing.")

# GAME VARIABLES
player_pos = START
energy = 100
durability = 100
lives = 2
money = 0

monsters = []
prizes = []
revealed_tiles = []

question_active = False
active_monster_name = ""
active_monster_position = None

question_text = ""
question_answer = 0
answer_input = ""

defeat_message = ""
defeat_timer = 0

message = "Find the exit! Monster battles are optional."
game_state = "playing"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def draw_text(text, font, color, x, y):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))


def make_question(name):
    questions = {
        "Goblin": ("2 + 3 x 2 = ?", 8),
        "Skeleton": ("(4 + 2) x 2 = ?", 12),
        "Orc": ("15 - 2 x 4 = ?", 7),
        "Dragon": ("3 x 4 + 2 = ?", 14),
        "Dark Beast": ("(8 - 2) x 3 = ?", 18),
        "Mimic": ("(9 + 3) / 2 = ?", 6)
    }

    return questions[name]


def get_defeat_message(name):
    messages = {
        "Goblin": "Bro got defeated by a calculator!",
        "Skeleton": "That was a bone-head decision!",
        "Orc": "Orc has left the group chat.",
        "Dragon": "Dragon rage-quit!",
        "Dark Beast": "Big scary monster. Tiny math skills!",
        "Mimic": "You can't fool the real treasure hunter!"
    }

    return messages[name]


def reveal_map(center):
    center_x, center_y = center

    for y in range(center_y - 2, center_y + 3):
        for x in range(center_x - 2, center_x + 3):

            if 0 <= x < COLS and 0 <= y < ROWS:
                position = (x, y)

                if position not in revealed_tiles:
                    revealed_tiles.append(position)


def find_path(start, goal, blocked_positions=None):
    if blocked_positions is None:
        blocked_positions = []

    queue = [start]
    came_from = {start: None}

    while queue:
        current = queue.pop(0)

        if current == goal:
            break

        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        for dx, dy in directions:
            next_position = (current[0] + dx, current[1] + dy)
            x, y = next_position

            inside_maze = 0 <= x < COLS and 0 <= y < ROWS
            is_open = inside_maze and maze[y][x] == "."

            if is_open and next_position not in came_from and next_position not in blocked_positions:
                queue.append(next_position)
                came_from[next_position] = current

    if goal not in came_from:
        return []

    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = came_from[current]

    path.reverse()
    return path


# --------------------------------------------------
# DRAW GAME CHARACTERS
# --------------------------------------------------

def draw_stone_wall(x, y):
    rect = pygame.Rect(x, y, TILE, TILE)

    pygame.draw.rect(screen, (62, 69, 82), rect)

    pygame.draw.rect(screen, (105, 116, 132),
                     (x + 2, y + 2, TILE - 4, 5))

    pygame.draw.line(screen, (35, 40, 50),
                     (x + 2, y + 23), (x + TILE - 2, y + 23), 3)

    pygame.draw.line(screen, (35, 40, 50),
                     (x + 22, y + 4), (x + 22, y + 22), 2)

    pygame.draw.line(screen, (35, 40, 50),
                     (x + 12, y + 25), (x + 12, y + TILE - 3), 2)

    pygame.draw.rect(screen, (25, 30, 40), rect, 2)

    pygame.draw.line(screen, (130, 140, 155),
                     (x + 3, y + 3), (x + 18, y + 3), 2)


def draw_hunter(cx, cy):
    if hunter_image is not None:
        image_rect = hunter_image.get_rect(center=(cx, cy))
        screen.blit(hunter_image, image_rect)

    else:
        pygame.draw.polygon(screen, (65, 45, 43), [
            (cx - 16, cy + 18), (cx - 12, cy - 5),
            (cx, cy - 13), (cx + 13, cy - 5), (cx + 17, cy + 18)
        ])

        pygame.draw.circle(screen, (35, 34, 43), (cx, cy - 11), 13)
        pygame.draw.circle(screen, (12, 17, 25), (cx, cy - 9), 9)

        pygame.draw.circle(screen, (60, 210, 255), (cx - 4, cy - 9), 2)
        pygame.draw.circle(screen, (60, 210, 255), (cx + 4, cy - 9), 2)

        pygame.draw.line(screen, (190, 195, 205),
                         (cx + 13, cy + 6), (cx + 23, cy - 12), 3)

        pygame.draw.circle(screen, (245, 180, 60), (cx - 15, cy + 7), 5)


def draw_monster(cx, cy, name):

    if name == "Goblin":
        pygame.draw.polygon(screen, (70, 175, 80),
                            [(cx - 13, cy - 10), (cx - 25, cy - 20), (cx - 20, cy - 3)])
        pygame.draw.polygon(screen, (70, 175, 80),
                            [(cx + 13, cy - 10), (cx + 25, cy - 20), (cx + 20, cy - 3)])
        pygame.draw.circle(screen, (75, 190, 85), (cx, cy - 5), 16)
        pygame.draw.circle(screen, WHITE, (cx - 6, cy - 8), 3)
        pygame.draw.circle(screen, WHITE, (cx + 6, cy - 8), 3)
        pygame.draw.circle(screen, BLACK, (cx - 6, cy - 8), 1)
        pygame.draw.circle(screen, BLACK, (cx + 6, cy - 8), 1)
        pygame.draw.arc(screen, BLACK, (cx - 7, cy - 3, 14, 10), 3.2, 6.1, 2)

    elif name == "Skeleton":
        pygame.draw.circle(screen, (220, 218, 195), (cx, cy - 8), 15)
        pygame.draw.circle(screen, BLACK, (cx - 6, cy - 10), 4)
        pygame.draw.circle(screen, BLACK, (cx + 6, cy - 10), 4)
        pygame.draw.line(screen, BLACK, (cx, cy - 5), (cx, cy + 1), 2)
        pygame.draw.line(screen, (230, 225, 205), (cx, cy + 7), (cx, cy + 21), 4)
        pygame.draw.line(screen, (230, 225, 205), (cx - 10, cy + 11), (cx + 10, cy + 11), 4)
        pygame.draw.line(screen, (230, 225, 205), (cx - 8, cy + 7), (cx - 8, cy + 19), 3)
        pygame.draw.line(screen, (230, 225, 205), (cx + 8, cy + 7), (cx + 8, cy + 19), 3)

    elif name == "Orc":
        pygame.draw.circle(screen, (105, 145, 65), (cx, cy - 5), 17)
        pygame.draw.polygon(screen, (240, 235, 205),
                            [(cx - 10, cy + 5), (cx - 5, cy + 5), (cx - 7, cy + 16)])
        pygame.draw.polygon(screen, (240, 235, 205),
                            [(cx + 10, cy + 5), (cx + 5, cy + 5), (cx + 7, cy + 16)])
        pygame.draw.circle(screen, WHITE, (cx - 6, cy - 9), 3)
        pygame.draw.circle(screen, WHITE, (cx + 6, cy - 9), 3)
        pygame.draw.circle(screen, BLACK, (cx - 6, cy - 9), 1)
        pygame.draw.circle(screen, BLACK, (cx + 6, cy - 9), 1)

    elif name == "Dragon":
        pygame.draw.polygon(screen, (160, 65, 65),
                            [(cx - 8, cy - 4), (cx - 25, cy - 22),
                             (cx - 22, cy + 8), (cx - 5, cy + 10)])
        pygame.draw.polygon(screen, (160, 65, 65),
                            [(cx + 8, cy - 4), (cx + 25, cy - 22),
                             (cx + 22, cy + 8), (cx + 5, cy + 10)])
        pygame.draw.circle(screen, (195, 75, 60), (cx, cy - 3), 15)
        pygame.draw.polygon(screen, (210, 195, 135),
                            [(cx - 8, cy - 15), (cx - 14, cy - 25), (cx - 2, cy - 17)])
        pygame.draw.polygon(screen, (210, 195, 135),
                            [(cx + 8, cy - 15), (cx + 14, cy - 25), (cx + 2, cy - 17)])
        pygame.draw.circle(screen, GOLD, (cx - 5, cy - 5), 3)
        pygame.draw.circle(screen, GOLD, (cx + 5, cy - 5), 3)

    elif name == "Dark Beast":
        pygame.draw.polygon(screen, (80, 60, 110),
                            [(cx - 10, cy - 12), (cx - 18, cy - 27), (cx - 2, cy - 18)])
        pygame.draw.polygon(screen, (80, 60, 110),
                            [(cx + 10, cy - 12), (cx + 18, cy - 27), (cx + 2, cy - 18)])
        pygame.draw.circle(screen, (55, 45, 80), (cx, cy - 3), 18)
        pygame.draw.circle(screen, (220, 75, 235), (cx - 6, cy - 7), 3)
        pygame.draw.circle(screen, (220, 75, 235), (cx + 6, cy - 7), 3)
        pygame.draw.arc(screen, (170, 145, 195),
                        (cx - 8, cy - 1, 16, 12), 3.2, 6.1, 2)

    elif name == "Mimic":
        # A treasure chest that is secretly a monster.
        pygame.draw.rect(screen, (115, 65, 35),
                         (cx - 18, cy - 8, 36, 25), border_radius=5)
        pygame.draw.rect(screen, (190, 125, 45),
                         (cx - 19, cy - 14, 38, 12), border_radius=5)
        pygame.draw.rect(screen, GOLD,
                         (cx - 3, cy - 5, 6, 10), border_radius=2)
        pygame.draw.circle(screen, (255, 90, 90), (cx - 7, cy - 17), 3)
        pygame.draw.circle(screen, (255, 90, 90), (cx + 7, cy - 17), 3)


# DRAW PRIZES AND EXIT

def draw_prize(cx, cy, kind):
    if kind == "coin":
        pygame.draw.circle(screen, (150, 105, 20), (cx, cy), 12)
        pygame.draw.circle(screen, GOLD, (cx, cy), 9)
        draw_text("$", small_font, (125, 80, 15), cx - 4, cy - 8)

    elif kind == "food":
        pygame.draw.circle(screen, (185, 55, 55), (cx, cy + 2), 10)
        pygame.draw.ellipse(screen, (75, 160, 75), (cx - 2, cy - 12, 8, 7))

    else:
        pygame.draw.polygon(screen, (155, 175, 195), [
            (cx, cy - 13), (cx + 12, cy - 7),
            (cx + 9, cy + 8), (cx, cy + 15),
            (cx - 9, cy + 8), (cx - 12, cy - 7)
        ])
        pygame.draw.polygon(screen, (75, 90, 110), [
            (cx, cy - 7), (cx + 6, cy - 3),
            (cx + 4, cy + 6), (cx, cy + 10),
            (cx - 4, cy + 6), (cx - 6, cy - 3)
        ])


def draw_exit(cx, cy):
    pygame.draw.rect(screen, (85, 55, 35), (cx - 13, cy - 17, 26, 34), border_radius=3)
    pygame.draw.rect(screen, (175, 125, 65), (cx - 9, cy - 13, 18, 30), border_radius=2)
    pygame.draw.circle(screen, GOLD, (cx + 5, cy + 2), 2)
    pygame.draw.rect(screen, GOLD, (cx - 17, cy - 21, 34, 4), border_radius=2)


# DRAW MAZE

def draw_maze():
    for y in range(ROWS):
        for x in range(COLS):
            px = MAP_X + x * TILE
            py = MAP_Y + y * TILE
            position = (x, y)
            rect = pygame.Rect(px, py, TILE, TILE)

            if position not in revealed_tiles:
                pygame.draw.rect(screen, (5, 7, 12), rect)
                pygame.draw.rect(screen, (13, 16, 23), rect, 1)

            elif maze[y][x] == "#":
                draw_stone_wall(px, py)

            else:
                if (x + y) % 2 == 0:
                    floor_color = (55, 61, 69)
                else:
                    floor_color = (49, 55, 63)

                pygame.draw.rect(screen, floor_color, rect)
                pygame.draw.rect(screen, (40, 45, 53), rect, 1)
                pygame.draw.circle(screen, (66, 72, 80), (px + 8, py + 9), 2)

    if EXIT in revealed_tiles:
        exit_cx = MAP_X + EXIT[0] * TILE + TILE // 2
        exit_cy = MAP_Y + EXIT[1] * TILE + TILE // 2
        draw_exit(exit_cx, exit_cy)

    for monster in monsters:
        (mx, my) = monster[0]
        monster_name = monster[1]

        if (mx, my) in revealed_tiles:
            draw_monster(
                MAP_X + mx * TILE + TILE // 2,
                MAP_Y + my * TILE + TILE // 2,
                monster_name
            )

    for prize in prizes:
        px, py = prize[0]

        if (px, py) in revealed_tiles:
            draw_prize(
                MAP_X + px * TILE + TILE // 2,
                MAP_Y + py * TILE + TILE // 2,
                prize[1]
            )

    hx, hy = player_pos

    draw_hunter(
        MAP_X + hx * TILE + TILE // 2,
        MAP_Y + hy * TILE + TILE // 2
    )


# --------------------------------------------------
# STATUS PANEL
# --------------------------------------------------

def draw_wrapped_text(text, font, color, x, y, max_width, line_height):
    words = text.split(" ")
    line = ""

    for word in words:
        test_line = line + word + " "

        if font.size(test_line)[0] <= max_width:
            line = test_line
        else:
            draw_text(line.strip(), font, color, x, y)
            y += line_height
            line = word + " "

    if line:
        draw_text(line.strip(), font, color, x, y)


def draw_panel():
    pygame.draw.rect(
        screen, DARK_PANEL,
        (PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT)
    )

    draw_text("MAZEBOUND", big_font, GOLD, PANEL_X + 25, PANEL_Y + 5)
    draw_text("THE MONSTER HUNTER", normal_font, WHITE, PANEL_X + 25, PANEL_Y + 48)

    pygame.draw.line(
        screen, GOLD,
        (PANEL_X + 25, PANEL_Y + 85),
        (PANEL_X + PANEL_WIDTH - 25, PANEL_Y + 85), 3
    )

    draw_text("PLAYER STATUS", medium_font, GOLD, PANEL_X + 25, PANEL_Y + 95)

    draw_text("Energy: " + str(energy), normal_font, WHITE, PANEL_X + 25, PANEL_Y + 130)
    draw_text("Durability: " + str(durability), normal_font, WHITE, PANEL_X + 25, PANEL_Y + 155)
    draw_text("Lives: " + str(lives), normal_font, RED, PANEL_X + 25, PANEL_Y + 180)
    draw_text("Money: $" + str(money), normal_font, WHITE, PANEL_X + 25, PANEL_Y + 205)

    pygame.draw.line(
        screen, GOLD,
        (PANEL_X + 25, PANEL_Y + 255),
        (PANEL_X + PANEL_WIDTH - 25, PANEL_Y + 255), 3
    )

    draw_text("CONTROLS", medium_font, GOLD, PANEL_X + 25, PANEL_Y + 265)

    draw_text("WASD / Arrows: Move", small_font, WHITE, PANEL_X + 25, PANEL_Y + 300)
    draw_text("ENTER: Submit answer", small_font, WHITE, PANEL_X + 25, PANEL_Y + 325)
    draw_text("R: Restart after game", small_font, WHITE, PANEL_X + 25, PANEL_Y + 350)
    draw_text("ESC: Quit", small_font, WHITE, PANEL_X + 25, PANEL_Y + 375)

    pygame.draw.line(
        screen, GOLD,
        (PANEL_X + 25, PANEL_Y + 405),
        (PANEL_X + PANEL_WIDTH - 25, PANEL_Y + 405), 3
    )

    draw_text("ITEMS", medium_font, GOLD, PANEL_X + 25, PANEL_Y + 415)

    draw_text("$ = Coins", small_font, WHITE, PANEL_X + 25, PANEL_Y + 450)
    draw_text("F = Apple (+15 Energy)", small_font, WHITE, PANEL_X + 25, PANEL_Y + 473)
    draw_text("A = Shield (+15 Durability)", small_font, WHITE, PANEL_X + 25, PANEL_Y + 496)

    pygame.draw.line(
        screen, GOLD,
        (PANEL_X + 25, PANEL_Y + 523),
        (PANEL_X + PANEL_WIDTH - 25, PANEL_Y + 523), 3
    )

    draw_text("MESSAGE", medium_font, GOLD, PANEL_X + 25, PANEL_Y + 533)

    draw_wrapped_text(
        message, small_font, WHITE,
        PANEL_X + 25, PANEL_Y + 565,
        PANEL_WIDTH - 50, 18
    )


# --------------------------------------------------
# POPUPS
# --------------------------------------------------

def draw_question():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 135, 500, 270)

    pygame.draw.rect(screen, (30, 35, 50), box, border_radius=18)
    pygame.draw.rect(screen, GOLD, box, 3, border_radius=18)

    draw_text("MONSTER CHALLENGE", medium_font, GOLD, box.x + 85, box.y + 25)
    draw_text(active_monster_name.upper(), normal_font, WHITE, box.x + 185, box.y + 70)
    draw_text(question_text, big_font, WHITE, box.x + 95, box.y + 112)
    draw_text("Your answer: " + answer_input, medium_font, GREEN, box.x + 120, box.y + 170)
    draw_text("Type a number and press ENTER", small_font, WHITE, box.x + 125, box.y + 220)


def draw_defeat_popup():
    box = pygame.Rect(WIDTH // 2 - 270, HEIGHT // 2 - 80, 540, 160)

    pygame.draw.rect(screen, (25, 55, 45), box, border_radius=18)
    pygame.draw.rect(screen, GOLD, box, 4, border_radius=18)

    draw_text("MONSTER DEFEATED!", medium_font, GOLD, box.x + 145, box.y + 22)
    draw_text(defeat_message, normal_font, WHITE, box.x + 45, box.y + 65)
    draw_text("+$500 REWARD", medium_font, GREEN, box.x + 190, box.y + 108)


def draw_end_screen():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 190))
    screen.blit(overlay, (0, 0))

    box = pygame.Rect(WIDTH // 2 - 260, HEIGHT // 2 - 125, 520, 250)

    if game_state == "won":
        border_color = GOLD
    else:
        border_color = RED

    pygame.draw.rect(screen, (28, 35, 48), box, border_radius=18)
    pygame.draw.rect(screen, border_color, box, 4, border_radius=18)

    if game_state == "won":
        draw_text("YOU ESCAPED THE MAZE!", medium_font, GOLD, box.x + 105, box.y + 42)

        draw_text("You reached the exit!", normal_font, WHITE, box.x + 155, box.y + 100)

        draw_text("Final money: $" + str(money), normal_font, GREEN, box.x + 170, box.y + 140)

    else:
        draw_text("GAME OVER", big_font, RED, box.x + 180, box.y + 40)
        draw_text("You ran out of lives.", normal_font, WHITE, box.x + 165, box.y + 105)

    draw_text("Press R to play again or ESC to quit", small_font, WHITE, box.x + 125, box.y + 195)


# --------------------------------------------------
# RESET GAME
# --------------------------------------------------

def reset_game():
    global player_pos, energy, durability, lives, money, EXIT, previous_exit
    global monsters, prizes, revealed_tiles
    global question_active, active_monster_name, active_monster_position
    global question_text, question_answer, answer_input
    global defeat_message, defeat_timer, message, game_state

    player_pos = START
    energy = 100
    durability = 100
    lives = 2
    money = 0

    monsters = []
    prizes = []
    revealed_tiles = []

    question_active = False
    active_monster_name = ""
    active_monster_position = None

    question_text = ""
    question_answer = 0
    answer_input = ""

    defeat_message = ""
    defeat_timer = 0

    message = "Find the exit! Monster battles are optional."
    game_state = "playing"

    # Find possible exit spaces that are far enough from the start.
    exit_choices = []

    for y in range(ROWS):
        for x in range(COLS):
            position = (x, y)

            if maze[y][x] == "." and position != START:
                path = find_path(START, position)

                if len(path) >= 16:
                    guard_positions = [
                        path[len(path) // 4],
                        path[len(path) // 2],
                        path[(3 * len(path)) // 4]
                    ]

                    alternate_path = find_path(START, position, guard_positions)

                    if alternate_path:
                        exit_choices.append((position, path, guard_positions, alternate_path))

    # Do not use the same exit two games in a row.
    if previous_exit is not None and len(exit_choices) > 1:
        different_choices = []

        for choice in exit_choices:
            if choice[0] != previous_exit:
                different_choices.append(choice)

        exit_choices = different_choices

    EXIT, exit_path, path_monsters, safe_path = random.choice(exit_choices)
    previous_exit = EXIT

    # Shuffle the monster names so they do not appear in a fixed order.
    monster_names = MONSTER_ORDER[:]
    random.shuffle(monster_names)

    # Put three monsters along the main route.
    # All monsters are optional. The player can reach the exit at any time.
    for i in range(3):
        monsters.append((path_monsters[i], monster_names[i]))

    # Find spaces for the remaining monsters.
    monster_spaces = []

    for y in range(ROWS):
        for x in range(COLS):
            position = (x, y)

            if maze[y][x] == ".":
                if position != START and position != EXIT:
                    if position not in path_monsters and position not in exit_path and position not in safe_path:
                        monster_spaces.append(position)

    random.shuffle(monster_spaces)

    # Put the remaining three monsters away from the alternate escape route.
    for i in range(3, len(monster_names)):
        monsters.append((monster_spaces.pop(), monster_names[i]))

    # Find spaces for prizes. Prizes cannot share a monster or exit tile.
    available_spaces = []

    for y in range(ROWS):
        for x in range(COLS):
            position = (x, y)

            if maze[y][x] == "." and position != START and position != EXIT:
                is_monster_space = False

                for monster in monsters:
                    if monster[0] == position:
                        is_monster_space = True
                        break

                if not is_monster_space:
                    available_spaces.append(position)

    random.shuffle(available_spaces)

    # Add 4 coins, 1 apple, and 1 shield.
    for i in range(4):
        coin_amount = random.choice([100, 150, 200])
        prizes.append((available_spaces.pop(), "coin", coin_amount))

    prizes.append((available_spaces.pop(), "food", 15))
    prizes.append((available_spaces.pop(), "armor", 15))

    reveal_map(player_pos)


# --------------------------------------------------
# COLLECT PRIZES
# --------------------------------------------------

def collect_prize():
    global energy, durability, money, message

    for prize in prizes:

        if prize[0] == player_pos:

            if prize[1] == "coin":
                money += prize[2]
                message = "You found a coin worth $" + str(prize[2]) + "!"

            elif prize[1] == "food":
                energy = min(100, energy + prize[2])
                message = "You found an apple. 15 energy restored!"

            else:
                durability = min(100, durability + prize[2])
                message = "You found a shield. 15 durability restored!"

            prizes.remove(prize)
            break


# --------------------------------------------------
# ANSWER MONSTER QUESTIONS
# --------------------------------------------------

def check_answer():
    global player_pos, energy, durability, lives, money, message
    global question_active, answer_input, active_monster_position
    global defeat_message, defeat_timer, game_state

    if answer_input == str(question_answer):

        # Remove the defeated monster
        for monster in monsters:

            if monster[0] == active_monster_position:
                monsters.remove(monster)
                break

        player_pos = active_monster_position
        money += 500

        defeat_message = get_defeat_message(active_monster_name)
        defeat_timer = 90

        message = "Correct! You earned $500."

        question_active = False
        answer_input = ""
        active_monster_position = None

        collect_prize()
        reveal_map(player_pos)

        if len(monsters) == 0:
            message = "All 6 defeated! Escape for the $500 exit reward + $1,000 bonus."

    else:
        lives -= 1
        energy = max(0, energy - 20)
        durability = max(0, durability - 20)
        answer_input = ""

        message = "Wrong answer! You lost 1 life, 20 energy, and 20 durability."

        if lives <= 0:
            game_state = "lost"
            question_active = False


# --------------------------------------------------
# MOVE PLAYER
# --------------------------------------------------

def move_player(dx, dy):
    global player_pos
    global question_active, active_monster_name, active_monster_position
    global question_text, question_answer, answer_input
    global message, game_state, money

    if game_state != "playing":
        return

    if question_active or defeat_timer > 0:
        return

    current_x, current_y = player_pos

    new_x = current_x + dx
    new_y = current_y + dy

    # Check maze boundaries
    if new_x < 0 or new_x >= COLS:
        return

    if new_y < 0 or new_y >= ROWS:
        return

    # Stop the player from walking through walls
    if maze[new_y][new_x] == "#":
        return

    new_position = (new_x, new_y)

    # Check if the player touched a monster
    for monster in monsters:

        if monster[0] == new_position:

            active_monster_position = new_position
            active_monster_name = monster[1]

            question_text, question_answer = make_question(active_monster_name)

            answer_input = ""
            question_active = True
            return

    # Move the player
    player_pos = new_position

    collect_prize()
    reveal_map(player_pos)

    # Check the exit
    if player_pos == EXIT:

        game_state = "won"

        # Every successful escape gives $500
        money += 500

        # Defeating all six monsters gives another $1,000
        if len(monsters) == 0:
            money += 1000
            message = "You escaped! Exit reward: $500 + all-monsters bonus: $1,000!"
        else:
            message = "You escaped! You earned $500 for reaching the exit."


# --------------------------------------------------
# START GAME
# --------------------------------------------------

reset_game()

running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif game_state in ("won", "lost"):

                if event.key == pygame.K_r:
                    reset_game()

            elif defeat_timer > 0:
                pass

            elif question_active:

                if event.key == pygame.K_BACKSPACE:
                    answer_input = answer_input[:-1]

                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    check_answer()

                elif event.unicode.isdigit() and len(answer_input) < 4:
                    answer_input += event.unicode

            else:

                if event.key in (pygame.K_UP, pygame.K_w):
                    move_player(0, -1)

                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    move_player(0, 1)

                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    move_player(-1, 0)

                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    move_player(1, 0)

    # DRAW EVERYTHING
    screen.fill((13, 17, 25))

    draw_text("MAZEBOUND: THE MONSTER HUNTER", big_font, GOLD, 30, 28)
    draw_text("Explore. Solve. Survive.", small_font, (185, 195, 210), 34, 78)

    draw_maze()
    draw_panel()

    if question_active:
        draw_question()

    if defeat_timer > 0:
        draw_defeat_popup()
        defeat_timer -= 1

    if game_state in ("won", "lost"):
        draw_end_screen()

    pygame.display.flip()
    clock.tick(30)

pygame.quit()

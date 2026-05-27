import pygame
import random
import sys

# =========================
# MODERN TETRIS GAME
# =========================

pygame.init()
pygame.mixer.init()

# =========================
# SETTINGS
# =========================

WIDTH = 1000
HEIGHT = 720

GRID_WIDTH = 10
GRID_HEIGHT = 20
CELL_SIZE = 32

PLAY_X = 320
PLAY_Y = 40

SIDE_PANEL_X = PLAY_X + GRID_WIDTH * CELL_SIZE + 40

FPS = 60

BG = (15, 18, 30)
GRID_COLOR = (40, 44, 70)
WHITE = (255, 255, 255)
GRAY = (120, 120, 120)

# =========================
# SCREEN
# =========================

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Modern Tetris")
clock = pygame.time.Clock()

# =========================
# FONTS
# =========================

font = pygame.font.SysFont("consolas", 24)
small_font = pygame.font.SysFont("consolas", 18)
big_font = pygame.font.SysFont("consolas", 48)

# =========================
# SHAPES
# =========================

SHAPES = {
    'I': [
        ['....',
         'XXXX',
         '....',
         '....'],

        ['..X.',
         '..X.',
         '..X.',
         '..X.']
    ],

    'O': [
        ['.XX.',
         '.XX.',
         '....',
         '....']
    ],

    'T': [
        ['.X..',
         'XXX.',
         '....',
         '....'],

        ['.X..',
         '.XX.',
         '.X..',
         '....'],

        ['....',
         'XXX.',
         '.X..',
         '....'],

        ['.X..',
         'XX..',
         '.X..',
         '....']
    ],

    'L': [
        ['..X.',
         'XXX.',
         '....',
         '....'],

        ['.X..',
         '.X..',
         '.XX.',
         '....'],

        ['....',
         'XXX.',
         'X...',
         '....'],

        ['XX..',
         '.X..',
         '.X..',
         '....']
    ],

    'J': [
        ['X...',
         'XXX.',
         '....',
         '....'],

        ['.XX.',
         '.X..',
         '.X..',
         '....'],

        ['....',
         'XXX.',
         '..X.',
         '....'],

        ['.X..',
         '.X..',
         'XX..',
         '....']
    ],

    'S': [
        ['.XX.',
         'XX..',
         '....',
         '....'],

        ['.X..',
         '.XX.',
         '..X.',
         '....']
    ],

    'Z': [
        ['XX..',
         '.XX.',
         '....',
         '....'],

        ['..X.',
         '.XX.',
         '.X..',
         '....']
    ]
}

COLORS = {
    'I': (0, 255, 255),
    'O': (255, 255, 0),
    'T': (180, 0, 255),
    'L': (255, 140, 0),
    'J': (0, 100, 255),
    'S': (0, 255, 0),
    'Z': (255, 0, 0)
}

# =========================
# PIECE CLASS
# =========================

class Piece:
    def __init__(self, shape_name):
        self.shape_name = shape_name
        self.rotations = SHAPES[shape_name]
        self.rotation = 0
        self.x = 3
        self.y = 0
        self.color = COLORS[shape_name]

    def image(self):
        return self.rotations[self.rotation % len(self.rotations)]

    def rotate(self):
        self.rotation = (self.rotation + 1) % len(self.rotations)

    def rotate_back(self):
        self.rotation = (self.rotation - 1) % len(self.rotations)

# =========================
# BOARD
# =========================

board = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

# =========================
# GAME VARIABLES
# =========================

score = 0
level = 1
lines_cleared = 0
fall_speed = 0.6
fall_timer = 0

hold_piece = None
hold_used = False

bag = []

# =========================
# FUNCTIONS
# =========================


def get_new_bag():
    shapes = list(SHAPES.keys())
    random.shuffle(shapes)
    return shapes


bag.extend(get_new_bag())


next_queue = []

for _ in range(5):
    if len(bag) == 0:
        bag.extend(get_new_bag())
    next_queue.append(Piece(bag.pop()))


current_piece = next_queue.pop(0)

if len(bag) == 0:
    bag.extend(get_new_bag())

next_queue.append(Piece(bag.pop()))



def valid_space(piece, offset_x=0, offset_y=0):
    shape = piece.image()

    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 'X':
                new_x = piece.x + x + offset_x
                new_y = piece.y + y + offset_y

                if new_x < 0 or new_x >= GRID_WIDTH:
                    return False

                if new_y >= GRID_HEIGHT:
                    return False

                if new_y >= 0:
                    if board[new_y][new_x] is not None:
                        return False

    return True



def lock_piece(piece):
    global hold_used

    shape = piece.image()

    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 'X':
                bx = piece.x + x
                by = piece.y + y

                if by >= 0:
                    board[by][bx] = piece.color

    clear_lines()
    hold_used = False



def clear_lines():
    global score, lines_cleared, level, fall_speed

    cleared = 0

    y = GRID_HEIGHT - 1

    while y >= 0:
        if None not in board[y]:
            del board[y]
            board.insert(0, [None for _ in range(GRID_WIDTH)])
            cleared += 1
        else:
            y -= 1

    if cleared > 0:
        lines_cleared += cleared

        if cleared == 1:
            score += 100 * level
        elif cleared == 2:
            score += 300 * level
        elif cleared == 3:
            score += 500 * level
        elif cleared == 4:
            score += 800 * level

        level = lines_cleared // 10 + 1

        fall_speed = max(0.08, 0.6 - (level - 1) * 0.04)



def spawn_piece():
    global current_piece

    current_piece = next_queue.pop(0)

    if len(bag) == 0:
        bag.extend(get_new_bag())

    next_queue.append(Piece(bag.pop()))

    if not valid_space(current_piece):
        return False

    return True



def hard_drop(piece):
    global score

    distance = 0

    while valid_space(piece, 0, 1):
        piece.y += 1
        distance += 1

    score += distance * 2



def hold_current():
    global hold_piece, current_piece, hold_used

    if hold_used:
        return

    hold_used = True

    if hold_piece is None:
        hold_piece = Piece(current_piece.shape_name)
        spawn_piece()
    else:
        temp = hold_piece.shape_name
        hold_piece = Piece(current_piece.shape_name)
        current_piece = Piece(temp)



def draw_grid():
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            rect = pygame.Rect(
                PLAY_X + x * CELL_SIZE,
                PLAY_Y + y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )

            pygame.draw.rect(screen, GRID_COLOR, rect, 1)

            if board[y][x]:
                pygame.draw.rect(screen, board[y][x], rect.inflate(-2, -2), border_radius=6)



def draw_piece(piece, ghost=False):
    shape = piece.image()

    color = piece.color

    if ghost:
        color = tuple(max(40, c // 3) for c in color)

    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 'X':
                px = PLAY_X + (piece.x + x) * CELL_SIZE
                py = PLAY_Y + (piece.y + y) * CELL_SIZE

                rect = pygame.Rect(px, py, CELL_SIZE, CELL_SIZE)

                pygame.draw.rect(screen, color, rect.inflate(-2, -2), border_radius=6)



def draw_ghost(piece):
    ghost = Piece(piece.shape_name)
    ghost.rotation = piece.rotation
    ghost.x = piece.x
    ghost.y = piece.y

    while valid_space(ghost, 0, 1):
        ghost.y += 1

    draw_piece(ghost, ghost=True)



def draw_ui():
    title = big_font.render("TETRIS", True, WHITE)
    screen.blit(title, (60, 40))

    score_text = font.render(f"Score: {score}", True, WHITE)
    level_text = font.render(f"Level: {level}", True, WHITE)
    lines_text = font.render(f"Lines: {lines_cleared}", True, WHITE)

    screen.blit(score_text, (60, 140))
    screen.blit(level_text, (60, 190))
    screen.blit(lines_text, (60, 240))

    hold_text = font.render("HOLD", True, WHITE)
    screen.blit(hold_text, (SIDE_PANEL_X, 40))

    next_text = font.render("NEXT", True, WHITE)
    screen.blit(next_text, (SIDE_PANEL_X, 260))

    if hold_piece:
        draw_preview_piece(hold_piece, SIDE_PANEL_X, 90)

    for i, piece in enumerate(next_queue):
        draw_preview_piece(piece, SIDE_PANEL_X, 310 + i * 90)

    controls = [
        "Controls:",
        "← → Move",
        "↑ Rotate",
        "↓ Soft Drop",
        "SPACE Hard Drop",
        "C Hold",
        "R Restart"
    ]

    for i, text in enumerate(controls):
        label = small_font.render(text, True, GRAY)
        screen.blit(label, (60, 420 + i * 28))



def draw_preview_piece(piece, x_offset, y_offset):
    shape = piece.image()

    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 'X':
                px = x_offset + x * 22
                py = y_offset + y * 22

                rect = pygame.Rect(px, py, 20, 20)

                pygame.draw.rect(screen, piece.color, rect, border_radius=5)



def draw_background():
    screen.fill(BG)

    for y in range(HEIGHT):
        color = (15, 18 + y // 20, 30 + y // 30)
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))



def reset_game():
    global board, score, level, lines_cleared
    global fall_speed, current_piece, hold_piece
    global next_queue, bag

    board = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

    score = 0
    level = 1
    lines_cleared = 0
    fall_speed = 0.6

    hold_piece = None

    bag = get_new_bag()

    next_queue = []

    for _ in range(5):
        if len(bag) == 0:
            bag.extend(get_new_bag())
        next_queue.append(Piece(bag.pop()))

    current_piece = next_queue.pop(0)

    if len(bag) == 0:
        bag.extend(get_new_bag())

    next_queue.append(Piece(bag.pop()))

    return current_piece


# =========================
# MAIN LOOP
# =========================

running = True
game_over = False

while running:
    dt = clock.tick(FPS) / 1000

    draw_background()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                current_piece = reset_game()
                game_over = False

            if not game_over:
                if event.key == pygame.K_LEFT:
                    if valid_space(current_piece, -1, 0):
                        current_piece.x -= 1

                elif event.key == pygame.K_RIGHT:
                    if valid_space(current_piece, 1, 0):
                        current_piece.x += 1

                elif event.key == pygame.K_DOWN:
                    if valid_space(current_piece, 0, 1):
                        current_piece.y += 1
                        score += 1

                elif event.key == pygame.K_UP:
                    current_piece.rotate()

                    if not valid_space(current_piece):
                        current_piece.rotate_back()

                elif event.key == pygame.K_SPACE:
                    hard_drop(current_piece)
                    lock_piece(current_piece)

                    if not spawn_piece():
                        game_over = True

                elif event.key == pygame.K_c:
                    hold_current()

    if not game_over:
        fall_timer += dt

        if fall_timer >= fall_speed:
            fall_timer = 0

            if valid_space(current_piece, 0, 1):
                current_piece.y += 1
            else:
                lock_piece(current_piece)

                if not spawn_piece():
                    game_over = True

        draw_grid()
        draw_ghost(current_piece)
        draw_piece(current_piece)
        draw_ui()

    else:
        draw_grid()
        draw_ui()

        over_text = big_font.render("GAME OVER", True, (255, 60, 60))
        restart_text = font.render("Press R to Restart", True, WHITE)

        screen.blit(over_text, (PLAY_X - 30, HEIGHT // 2 - 50))
        screen.blit(restart_text, (PLAY_X - 10, HEIGHT // 2 + 10))

    pygame.display.flip()

pygame.quit()
sys.exit()


import pygame
import sys
import time

pygame.init()

# ---------------- SETTINGS ----------------
WIDTH, HEIGHT = 760, 700
ROWS, COLS = 9, 9
CELL_SIZE = 60

BOARD_X = 30
BOARD_Y = 80
BOARD_SIZE = CELL_SIZE * 9

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku 0-8 Challenge")

clock = pygame.time.Clock()

FONT = pygame.font.SysFont("arial", 27, bold=True)
SMALL_FONT = pygame.font.SysFont("arial", 18)
TITLE_FONT = pygame.font.SysFont("arial", 34, bold=True)

BG = (19, 25, 50)
PANEL = (32, 42, 75)
WHITE = (245, 245, 255)
BLUE = (80, 170, 255)
GREEN = (80, 220, 150)
RED = (255, 100, 110)
GRID_COLOR = (130, 145, 180)

# -1 means empty. Numbers 0-8 are valid Sudoku values.
PUZZLE = [
    [4, 2, -1, -1, 6, -1, -1, -1, -1],
    [5, -1, -1, 0, 8, 3, -1, -1, -1],
    [-1, 7, 3, -1, -1, -1, -1, 5, -1],
    [7, -1, -1, -1, 5, -1, -1, -1, 2],
    [3, -1, -1, 7, -1, 2, -1, -1, 0],
    [6, -1, -1, -1, 1, -1, -1, -1, 5],
    [-1, 5, -1, -1, -1, -1, 1, 7, -1],
    [-1, -1, -1, 3, 0, 8, -1, -1, 4],
    [-1, -1, -1, -1, 7, -1, -1, 6, 8]
]

original_grid = [row[:] for row in PUZZLE]
grid = [row[:] for row in PUZZLE]

selected = None
game_won = False
start_time = time.time()
final_time = None
message = "Select a cell and enter numbers 0-8"


# ---------------- SUDOKU LOGIC ----------------

def valid_value(board, row, col, value):
    for i in range(9):
        if board[row][i] == value:
            return False

        if board[i][col] == value:
            return False

    box_row = (row // 3) * 3
    box_col = (col // 3) * 3

    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == value:
                return False

    return True


def solve_sudoku(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == -1:

                for number in range(9):
                    if valid_value(board, row, col, number):
                        board[row][col] = number

                        if solve_sudoku(board):
                            return True

                        board[row][col] = -1

                return False

    return True


def check_completed():
    for row in range(9):
        if -1 in grid[row]:
            return False

    for row in range(9):
        for col in range(9):
            value = grid[row][col]
            grid[row][col] = -1

            if not valid_value(grid, row, col, value):
                grid[row][col] = value
                return False

            grid[row][col] = value

    return True


# ---------------- TIMER ----------------

def get_timer():
    if final_time is not None:
        elapsed = final_time
    else:
        elapsed = int(time.time() - start_time)

    minutes = elapsed // 60
    seconds = elapsed % 60

    return f"{minutes:02}:{seconds:02}"


# ---------------- BACKGROUND ----------------

def draw_background():
    screen.fill(BG)

    for y in range(HEIGHT):
        color_value = int(30 + (y / HEIGHT) * 25)
        pygame.draw.line(
            screen,
            (color_value - 10, color_value, color_value + 35),
            (0, y),
            (WIDTH, y)
        )


# ---------------- DRAW BOARD ----------------

def draw_board():
    for row in range(9):
        for col in range(9):

            x = BOARD_X + col * CELL_SIZE
            y = BOARD_Y + row * CELL_SIZE

            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

            # Selected row and column
            if selected:
                sr, sc = selected

                if row == sr or col == sc:
                    pygame.draw.rect(
                        screen, (48, 65, 105), rect
                    )

            # Selected cell
            if selected == (row, col):
                pygame.draw.rect(
                    screen, (70, 100, 160), rect
                )

            value = grid[row][col]

            if value != -1:
                color = WHITE if original_grid[row][col] != -1 else BLUE

                text = FONT.render(str(value), True, color)

                screen.blit(
                    text,
                    text.get_rect(center=rect.center)
                )

    # Grid lines
    for i in range(10):
        thickness = 4 if i % 3 == 0 else 1

        pygame.draw.line(
            screen, GRID_COLOR,
            (BOARD_X + i * CELL_SIZE, BOARD_Y),
            (BOARD_X + i * CELL_SIZE, BOARD_Y + BOARD_SIZE),
            thickness
        )

        pygame.draw.line(
            screen, GRID_COLOR,
            (BOARD_X, BOARD_Y + i * CELL_SIZE),
            (BOARD_X + BOARD_SIZE, BOARD_Y + i * CELL_SIZE),
            thickness
        )


# ---------------- SIDE PANEL ----------------

def draw_panel():
    panel_x = 590

    pygame.draw.rect(
        screen, PANEL,
        (panel_x, 80, 150, 540),
        border_radius=15
    )

    title = SMALL_FONT.render("GAME TIMER", True, WHITE)
    screen.blit(title, (panel_x + 15, 105))

    timer_text = TITLE_FONT.render(get_timer(), True, GREEN)
    screen.blit(timer_text, (panel_x + 12, 135))

    controls = [
        "CONTROLS",
        "",
        "0 - 8 : Enter",
        "Arrows: Move",
        "Delete: Clear",
        "",
        "S : Solve",
        "R : Reset",
        "C : Clear",
        "ESC : Exit"
    ]

    y = 220

    for item in controls:
        color = BLUE if item == "CONTROLS" else WHITE

        text = SMALL_FONT.render(item, True, color)
        screen.blit(text, (panel_x + 12, y))

        y += 30


# ---------------- MESSAGE ----------------

def draw_message():
    color = GREEN if game_won else WHITE

    text = SMALL_FONT.render(message, True, color)

    screen.blit(text, (30, 640))


# ---------------- INPUT FUNCTIONS ----------------

def enter_number(number):
    global message, game_won, final_time

    if selected is None or game_won:
        return

    row, col = selected

    # Original puzzle numbers cannot be changed
    if original_grid[row][col] != -1:
        message = "Original numbers cannot be changed!"
        return

    old_value = grid[row][col]

    # Temporarily empty the cell to allow replacing its value
    grid[row][col] = -1

    if valid_value(grid, row, col, number):
        grid[row][col] = number
        message = "Number entered successfully!"

        if check_completed():
            game_won = True
            final_time = int(time.time() - start_time)
            message = "Congratulations! Sudoku completed!"
    else:
        grid[row][col] = old_value
        message = "Invalid move! Try another number."


def clear_selected():
    global message

    if selected is None or game_won:
        return

    row, col = selected

    if original_grid[row][col] == -1:
        grid[row][col] = -1
        message = "Cell cleared!"


def reset_game():
    global grid, selected, game_won
    global start_time, final_time, message

    grid = [row[:] for row in original_grid]
    selected = None
    game_won = False
    start_time = time.time()
    final_time = None
    message = "New game started!"


def clear_board():
    global grid, message, game_won, final_time

    if game_won:
        return

    grid = [row[:] for row in original_grid]
    message = "All entered numbers cleared!"


def solve_game():
    global grid, game_won, final_time, message

    if game_won:
        return

    solution = [row[:] for row in grid]

    if solve_sudoku(solution):
        grid = solution
        game_won = True
        final_time = int(time.time() - start_time)
        message = "Sudoku solved successfully!"
    else:
        message = "No solution found! Check your entries."


# ---------------- MAIN GAME LOOP ----------------

running = True

while running:

    draw_background()

    title = TITLE_FONT.render(
        "SUDOKU 0-8 CHALLENGE", True, WHITE
    )
    screen.blit(title, (30, 20))

    draw_board()
    draw_panel()
    draw_message()

    pygame.display.update()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:

            mx, my = event.pos

            if (
                BOARD_X <= mx < BOARD_X + BOARD_SIZE
                and BOARD_Y <= my < BOARD_Y + BOARD_SIZE
            ):
                col = (mx - BOARD_X) // CELL_SIZE
                row = (my - BOARD_Y) // CELL_SIZE

                selected = (row, col)

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_r:
                reset_game()

            elif event.key == pygame.K_c:
                clear_board()

            elif event.key == pygame.K_s:
                solve_game()

            elif event.key in (
                pygame.K_DELETE,
                pygame.K_BACKSPACE
            ):
                clear_selected()

            elif selected is not None and not game_won:

                number = None

                # Keyboard numbers 0 to 8
                if pygame.K_0 <= event.key <= pygame.K_8:
                    number = event.key - pygame.K_0

                # Numeric keypad numbers 0 to 8
                elif pygame.K_KP0 <= event.key <= pygame.K_KP8:
                    number = event.key - pygame.K_KP0

                if number is not None:
                    enter_number(number)

                # Move selected cell
                elif event.key == pygame.K_UP:
                    row, col = selected
                    selected = (max(0, row - 1), col)

                elif event.key == pygame.K_DOWN:
                    row, col = selected
                    selected = (min(8, row + 1), col)

                elif event.key == pygame.K_LEFT:
                    row, col = selected
                    selected = (row, max(0, col - 1))

                elif event.key == pygame.K_RIGHT:
                    row, col = selected
                    selected = (row, min(8, col + 1))

    clock.tick(60)


pygame.quit()
sys.exit()


import pygame
import random

pygame.init()

# ---------------- CONFIGURATION ----------------

WIDTH = 700
HEIGHT = 600

GAME_WIDTH = 200
GAME_HEIGHT = 400

BLOCK_SIZE = 20

TOP_LEFT_X = (WIDTH - GAME_WIDTH) // 2
TOP_LEFT_Y = HEIGHT - GAME_HEIGHT - 50

FPS = 25

# ---------------- SHAPES ----------------

shapes = [
    [[1, 5, 9, 13], [4, 5, 6, 7]],
    [[4, 5, 9, 10], [2, 6, 5, 9]],
    [[6, 7, 9, 10], [1, 5, 6, 10]],
    [[2, 1, 5, 9], [0, 4, 5, 6],
     [1, 5, 9, 8], [4, 5, 6, 10]],
    [[1, 2, 6, 10], [5, 6, 7, 9],
     [2, 6, 10, 11], [3, 5, 6, 7]],
    [[1, 4, 5, 6], [1, 4, 5, 9],
     [4, 5, 6, 9], [1, 5, 6, 9]],
    [[1, 2, 5, 6]]
]

# ---------------- COLORS ----------------

shapeColors = [
    (0, 255, 0),
    (255, 0, 0),
    (0, 255, 255),
    (255, 255, 0),
    (255, 165, 0),
    (0, 0, 255),
    (128, 0, 128)
]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (178, 190, 181)
GREEN = (16, 57, 34)

# ---------------- BLOCK CLASS ----------------

class Block:

    def __init__(self, x, y, shape_type):

        self.x = x
        self.y = y

        self.type = shape_type
        self.color = shape_type

        self.rotation = 0

    def image(self):

        return shapes[self.type][self.rotation]

    def rotate(self):

        self.rotation = (
            self.rotation + 1
        ) % len(shapes[self.type])


# ---------------- TETRIS CLASS ----------------

class Tetris:

    def __init__(self, height, width):

        self.height = height
        self.width = width

        self.level = 1
        self.score = 0

        self.state = "start"

        self.field = [
            [0 for _ in range(width)]
            for _ in range(height)
        ]

        self.block = None
        self.nextBlock = None

    # Create a new block

    def new_block(self):

        self.block = Block(
            3, 0,
            random.randint(0, len(shapes) - 1)
        )

    # Create next block

    def next_block(self):

        self.nextBlock = Block(
            3, 0,
            random.randint(0, len(shapes) - 1)
        )

    # Check collision

    def intersects(self):

        for i in range(4):

            for j in range(4):

                if i * 4 + j in self.block.image():

                    x = self.block.x + j
                    y = self.block.y + i

                    if (
                        x < 0 or
                        x >= self.width or
                        y >= self.height
                    ):
                        return True

                    if y >= 0 and self.field[y][x] > 0:
                        return True

        return False

    # Move block down

    def moveDown(self):

        self.block.y += 1

        if self.intersects():

            self.block.y -= 1
            self.freeze()

    # Automatic downward movement

    def go_down(self):

        self.moveDown()

    # Move block horizontally

    def moveHoriz(self, dx):

        old_x = self.block.x

        self.block.x += dx

        if self.intersects():

            self.block.x = old_x

    # Rotate block

    def rotate(self):

        old_rotation = self.block.rotation

        self.block.rotate()

        if self.intersects():

            self.block.rotation = old_rotation

    # Move block to bottom

    def moveBottom(self):

        while not self.intersects():

            self.block.y += 1

        self.block.y -= 1

        self.freeze()

    # Clear completed rows

    def break_lines(self):

        lines = 0

        row = self.height - 1

        while row >= 0:

            if all(self.field[row][j] > 0
                   for j in range(self.width)):

                del self.field[row]

                self.field.insert(
                    0,
                    [0 for _ in range(self.width)]
                )

                lines += 1

            else:

                row -= 1

        self.score += lines ** 2

        # Increase level after every 5 cleared rows
        self.level = 1 + self.score // 25

    # Freeze current block

    def freeze(self):

        for i in range(4):

            for j in range(4):

                if i * 4 + j in self.block.image():

                    x = self.block.x + j
                    y = self.block.y + i

                    if 0 <= y < self.height:
                        self.field[y][x] = self.block.color + 1

        self.break_lines()

        self.block = self.nextBlock

        self.next_block()

        if self.intersects():

            self.state = "gameover"

    # Draw next block

    def draw_next_block(self, screen):

        font = pygame.font.SysFont("Calibri", 25, True)

        label = font.render(
            "Next Shape",
            True,
            BLACK
        )

        sx = TOP_LEFT_X + GAME_WIDTH + 40
        sy = TOP_LEFT_Y + 100

        screen.blit(label, (sx, sy - 40))

        for i in range(4):

            for j in range(4):

                if i * 4 + j in self.nextBlock.image():

                    pygame.draw.rect(
                        screen,
                        shapeColors[self.nextBlock.color],
                        (
                            sx + j * 25,
                            sy + i * 25,
                            25,
                            25
                        )
                    )


# ---------------- DRAW GAME BOARD ----------------

def draw_board(screen, game):

    for i in range(game.height):

        for j in range(game.width):

            pygame.draw.rect(
                screen,
                GRAY,
                (
                    TOP_LEFT_X + BLOCK_SIZE * j,
                    TOP_LEFT_Y + BLOCK_SIZE * i,
                    BLOCK_SIZE,
                    BLOCK_SIZE
                ),
                1
            )

            if game.field[i][j] > 0:

                pygame.draw.rect(
                    screen,
                    shapeColors[game.field[i][j] - 1],
                    (
                        TOP_LEFT_X + BLOCK_SIZE * j + 1,
                        TOP_LEFT_Y + BLOCK_SIZE * i + 1,
                        BLOCK_SIZE - 2,
                        BLOCK_SIZE - 2
                    )
                )

    # Draw moving block

    if game.block is not None:

        for i in range(4):

            for j in range(4):

                if i * 4 + j in game.block.image():

                    pygame.draw.rect(
                        screen,
                        shapeColors[game.block.color],
                        (
                            TOP_LEFT_X + BLOCK_SIZE *
                            (j + game.block.x) + 1,

                            TOP_LEFT_Y + BLOCK_SIZE *
                            (i + game.block.y) + 1,

                            BLOCK_SIZE - 2,
                            BLOCK_SIZE - 2
                        )
                    )


# ---------------- START GAME ----------------

def startGame(screen):

    clock = pygame.time.Clock()

    game = Tetris(20, 10)

    counter = 0

    pressing_down = False

    running = True

    while running:

        counter += 1

        if counter > 100000:
            counter = 0

        if game.block is None:

            game.new_block()

        if game.nextBlock is None:

            game.next_block()

        # Automatic movement

        if game.state == "start":

            speed = max(1, FPS // game.level // 2)

            if counter % speed == 0 or pressing_down:

                game.go_down()

        # Keyboard events

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                return False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    return True

                if game.state == "gameover":
                    continue

                if event.key == pygame.K_UP:

                    game.rotate()

                elif event.key == pygame.K_DOWN:

                    game.moveDown()

                elif event.key == pygame.K_LEFT:

                    game.moveHoriz(-1)

                elif event.key == pygame.K_RIGHT:

                    game.moveHoriz(1)

                elif event.key == pygame.K_SPACE:

                    game.moveBottom()

            if event.type == pygame.KEYUP:

                if event.key == pygame.K_DOWN:

                    pressing_down = False

        # Draw background

        screen.fill(WHITE)

        # Draw board

        draw_board(screen, game)

        # Score

        font = pygame.font.SysFont(
            "Calibri", 35, True
        )

        score_text = font.render(
            "Score: " + str(game.score),
            True,
            BLACK
        )

        level_text = font.render(
            "Level: " + str(game.level),
            True,
            BLACK
        )

        screen.blit(score_text, (20, 30))
        screen.blit(level_text, (20, 80))

        # Next block

        game.draw_next_block(screen)

        # Game over screen

        if game.state == "gameover":

            over_font = pygame.font.SysFont(
                "Calibri", 45, True
            )

            message = over_font.render(
                "GAME OVER",
                True,
                (255, 0, 0)
            )

            restart = pygame.font.SysFont(
                "Calibri", 25
            ).render(
                "Press ESC to restart",
                True,
                BLACK
            )

            screen.blit(message, (260, 230))
            screen.blit(restart, (270, 290))

        pygame.display.flip()

        clock.tick(FPS)

    return True


# ---------------- MAIN MENU ----------------

def main():

    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT)
    )

    pygame.display.set_caption(
        "Tetris Game - Python Pygame"
    )

    run = True

    while run:

        screen.fill(GREEN)

        font = pygame.font.SysFont(
            "Calibri", 55, True
        )

        label = font.render(
            "TETRIS GAME",
            True,
            WHITE
        )

        screen.blit(label, (190, 180))

        font2 = pygame.font.SysFont(
            "Calibri", 30
        )

        start_text = font2.render(
            "Press ANY KEY to begin!",
            True,
            WHITE
        )

        screen.blit(start_text, (175, 280))

        pygame.display.update()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                run = False

            elif event.type == pygame.KEYDOWN:

                run = startGame(screen)

    pygame.quit()


# ---------------- RUN PROGRAM ----------------

if __name__ == "__main__":

    main()

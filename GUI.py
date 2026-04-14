import pygame
pygame.font.init()
from csp import validate_value, solve_with_ai, generate_random_puzzle

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 150, 0)
GRAY = (200, 200, 200)

# CUBE CLASS (Grid Cell)
class Cube:
    def __init__(self, value, r, c, width, height):
        self.value = value
        self.row = r
        self.col = c
        self.width = width
        self.height = height
        self.selected = False
        self.invalid = False  # highlight errors

    def set_value(self, v):
        self.value = v

    def draw(self, win):
        font = pygame.font.SysFont("comicsans", 40)
        gap = self.width / 9
        x = self.col * gap
        y = self.row * gap

        # Draw value
        if self.value != 0:
            color = BLACK #RED if self.invalid else BLACK 
            text = font.render(str(self.value), True, color)
            win.blit(text, (x + (gap/2 - text.get_width()/2), 
                            y + (gap/2 - text.get_height()/2)))

        # Draw selection box
        if self.selected:
            pygame.draw.rect(win, GREEN, (x, y, gap, gap), 3)

# GRID CLASS
class Grid:
    def __init__(self, width, height, win):
        self.width = width
        self.height = height
        self.win = win
        self.cubes = [[Cube(0, r, c, width, height) for c in range(9)] for r in range(9)]
        self.selected = None
    
    # Returns 9×9 matrix for solver
    def get_board(self):
        return [[self.cubes[r][c].value for c in range(9)] for r in range(9)]

    # Set board values (used when solver returns solution)
    def set_board(self, board):
        for r in range(9):
            for c in range(9):
                self.cubes[r][c].set_value(board[r][c])

    # GUI interactions
    def select(self, r, c):
        for i in range(9):
            for j in range(9):
                self.cubes[i][j].selected = False
        self.cubes[r][c].selected = True
        self.selected = (r,c)

    def clear_selected(self):
        if self.selected:
            r, c = self.selected
            self.cubes[r][c].set_value(0)

    def place_number(self, num):
        if self.selected:
            r, c = self.selected
            board = self.get_board()
            # validate through CSP
            if validate_value(board, r, c, num):
                self.cubes[r][c].invalid = False
                self.cubes[r][c].set_value(num)
            else:
                self.cubes[r][c].invalid = True
    def draw(self):
        gap = self.width / 9

        # Grid lines
        for i in range(10):
            thick = 4 if i % 3 == 0 else 1
            pygame.draw.line(self.win, BLACK, (0, i*gap), (self.width, i*gap), thick)
            pygame.draw.line(self.win, BLACK, (i*gap, 0), (i*gap, self.height), thick)

        # Draw cubes
        for r in range(9):
            for c in range(9):
                self.cubes[r][c].draw(self.win)

# BUTTON CLASS
class Button:
    def __init__(self, text, x, y, w, h, color, func):
        self.text = text
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.func = func

    def draw(self, win):
        pygame.draw.rect(win, self.color, self.rect)
        font = pygame.font.SysFont("comicsans", 30)
        text = font.render(self.text, True, BLACK)
        win.blit(text, (self.rect.x + self.rect.width/2 - text.get_width()/2,
                        self.rect.y + self.rect.height/2 - text.get_height()/2))

    def click(self, pos):
        if self.rect.collidepoint(pos):
            self.func()

# Other functions
def board_click(pos):
    if pos[0] < 540 and pos[1] < 540:
        gap = 540 / 9
        return (int(pos[1]//gap), int(pos[0]//gap))
    return None

def popup_message(win, text):
    # Popup window size
    popup_width = 300
    popup_height = 150
    
    # Popup position (centered)
    x = (win.get_width() // 2) - (popup_width // 2)
    y = (win.get_height() // 2) - (popup_height // 2)
    
    popup_rect = pygame.Rect(x, y, popup_width, popup_height)

    font = pygame.font.SysFont("comicsans", 28)
    ok_rect = pygame.Rect(x + 110, y + 90, 80, 40)  # OK button

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if ok_rect.collidepoint(event.pos):
                    waiting = False

        # Draw popup background
        pygame.draw.rect(win, (230, 230, 230), popup_rect)
        pygame.draw.rect(win, BLACK, popup_rect, 3)

        # Draw text
        text_surface = font.render(text, True, BLACK)
        win.blit(text_surface, (x + popup_width//2 - text_surface.get_width()//2,
                                y + 30))

        # Draw OK button
        pygame.draw.rect(win, (180,180,180), ok_rect)
        pygame.draw.rect(win, BLACK, ok_rect, 2)
        ok_text = font.render("OK", True, BLACK)
        win.blit(ok_text, (ok_rect.x + ok_rect.width/2 - ok_text.get_width()/2,
                           ok_rect.y + ok_rect.height/2 - ok_text.get_height()/2))

        pygame.display.update()

def solve_and_update(win, board):
    solution = solve_with_ai(board.get_board())
    if solution[0] is not None:
        board.set_board(solution[0])
    else:
        popup_message(win, "Unsolvable puzzle!")

# MAIN GUI LOOP
def main():
    pygame.init()
    win = pygame.display.set_mode((600, 700))
    pygame.display.set_caption("Sudoku")

    board = Grid(540, 540, win)

    # ---------------- Buttons ----------------
    buttons = [
        Button("Clear",   20, 560, 120, 50, GRAY, lambda: board.set_board([[0]*9 for _ in range(9)])),
        Button("Solve AI", 300, 560, 120, 50, GRAY, lambda: solve_and_update(win, board)),
        Button("Random",  440,560,120,50,GRAY, lambda: board.set_board(generate_random_puzzle("easy")))
    ]

    run = True
    key = None

    while run:
        win.fill(WHITE)
        board.draw()

        for b in buttons:
            b.draw(win)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()

                # Check buttons
                for b in buttons:
                    b.click(pos)

                # Check grid click
                clicked = board_click(pos)
                if clicked:
                    board.select(clicked[0], clicked[1])

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: key = 1
                if event.key == pygame.K_2: key = 2
                if event.key == pygame.K_3: key = 3
                if event.key == pygame.K_4: key = 4
                if event.key == pygame.K_5: key = 5
                if event.key == pygame.K_6: key = 6
                if event.key == pygame.K_7: key = 7
                if event.key == pygame.K_8: key = 8
                if event.key == pygame.K_9: key = 9
                if event.key == pygame.K_DELETE: board.clear_selected()
                if event.key == pygame.K_BACKSPACE: board.clear_selected()

                if key:
                    board.place_number(key)
                    key = None

if __name__ == "__main__":
    main()
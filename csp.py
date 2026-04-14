from collections import deque
from copy import deepcopy
import time
import random

LOG_FILENAME = "ac3_log.txt"
SUMMARY_FILENAME = "ac3_summary.txt"

class cell: # class for each cell to store current domain
    def __init__(self, px, py):
        self.domain = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        self.pos = (px, py)
    def set_domain(self,d):
        self.domain = d

class csp: # class for csp to store current board state
    def __init__(self):
        
        self.values = [[-1 for _ in range(9)] for _ in range(9)]
        self.cells = []
        self._pos_map = {}
        self.getneighbours = {}
        for i in range(0, 81):
            self.getneighbours[i] = []
        for i in range(0, 9):
            for j in range(0, 9):
                c = cell(i, j)
                self.cells.append(c)
                self._pos_map[(i, j)] = c
                for a in range(0, 9):
                    for b in range(0, 9):
                        if (a, b) != (i, j) and good_pair((a, b), (i, j), 0, 1):
                            self.getneighbours[a * 9 + b].append(c)

    def set_values(self,v):
        self.values = deepcopy(v)
    def get_cell(self, r,c): # i think you can use pos also
        return self._pos_map[(r,c)]

def good_pair(a, b, x, y): # check if a pair are compatible OR theres an arc (let x != y)
    if a[0] == b[0] or a[1] == b[1] or (a[0] // 3 == b[0] // 3 and a[1] // 3 == b[1] // 3):
        return x != y
    return True

def get_nighbors(game, Xi):
    return game.getneighbours[Xi.pos[0] * 9 + Xi.pos[1]]

def complete(csp): # returns Y if board is complete, F if failure, N otherwise
    for x in csp.cells:
        if len(x.domain) == 0:
            return 'F'
        if len(x.domain) != 1:
            return 'N'
    return 'Y'

def is_sloved(csp): # return bool
    for x in csp.cells:
        if len(x.domain) != 1:
            return False
    return True

def select_mrv(game): # select variable with minimum remaining values
    best = None
    bsize = 10 # larger than max domain size
    for v in game.cells:
        dsize = len(v.domain)
        if dsize > 1 and dsize < bsize:
            best = v
            bsize = dsize
            if bsize == 2:
                return best
    return best


def lcv_order(game, Xi): # return domain values of Xi ordered by least constraining value
     neghbors = get_nighbors(game, Xi)
     scores =[]
     for val in Xi.domain:
         elim = 0 
         for ngh in neghbors:
                if val in ngh.domain:
                    elim +=1
         scores.append((elim, val)) 
     scores.sort(key=lambda x: x[0]) # sort by elim count
     return [v for _, v in scores] # return ordered values only

def fc(game, Xi, val): # forward checking after assigning Xi=val
    r,c = Xi.pos

    Xi.set_domain([val])
    game.values[r][c] = val


    q = deque()
    for nbg in get_nighbors(game, Xi): # for each neighbor
        q.append((nbg, Xi))

  
    return AC3(game, q)

def backtrack(game): # backtrack to check if board has a solution
    #check failure 
    empty_board = [[-1 for _ in range(9)] for _ in range(9)]
    for x in game.cells:
        if len(x.domain) == 0:
            return [False, empty_board]
    #check if sloved
    if is_sloved(game):
        return [True, game.values]
    #mrv
    Xi = select_mrv(game)
    if Xi is None:
        return [False, empty_board]
    #lcv
    ordered_values = lcv_order(game, Xi)

    for val in ordered_values: 
        #create copy of game
        cur_values = game.values
        cur_cells = game.cells
        if fc(game, Xi, val): # forward check
            next_state = backtrack(game)
            if next_state[0]: # recursive call
                return [True, next_state[1]]
            game.values = cur_values
            game.cells = cur_cells
    return [False, empty_board]


def getArcs(csp, Xi): # find possible arcs given cell Xi
    arcs = []
    for i in csp.cells:
        if good_pair(i.pos, Xi.pos, 0, 1):
            arcs.append(i)
    return arcs

def revise(game, Xi, Xj, log_file=None, summary_file=None):
    global AC3_REVISIONS, AC3_PRUNED

    revised = False
    old_domain = Xi.domain[:]          # for summary
    new_domain = []
    removed_values = []                # collect removed vals for summary

    for x in Xi.domain:
        found_match = False
        supporting_y = None

        for y in Xj.domain:
            if good_pair(Xi.pos, Xj.pos, x, y):
                found_match = True
                supporting_y = y
                break

        if found_match:
            new_domain.append(x)
        else:
            revised = True
            AC3_PRUNED += 1
            removed_values.append(x)

            # full log file (unchanged format)
            if log_file:
                msg = (
                    f"Revising arc ({Xi.pos}, {Xj.pos})\n"
                    f"Current domain of {Xi.pos}: {Xi.domain}\n"
                    f"Domain of {Xj.pos}: {Xj.domain}\n"
                    f"Removed value {x} from {Xi.pos} because "
                    f"{f'no supporting value in {Xj.pos}' if supporting_y is None else ''}\n"
                )
                log_file.write(msg)

    # if domain changed
    if revised:
        AC3_REVISIONS += 1
        Xi.domain = new_domain

        # full log continued
        if log_file:
            log_file.write(f"Updated domain of {Xi.pos}: {Xi.domain}\n")

        # summary log
        if summary_file:
            summary_file.write(
                f"Arc {Xi.pos} -> {Xj.pos}\n"
                f"    Before: {old_domain}\n"
                f"    Removed: {removed_values}\n"
                f"    After: {new_domain}\n"
            )

        # singleton detection
        if len(new_domain) == 1:
            r, c = Xi.pos
            game.values[r][c] = new_domain[0]

            if log_file:
                log_file.write(f"{Xi.pos} became singleton -> assigned {new_domain[0]}\n")

            if summary_file:
                summary_file.write(
                    f"    Singleton assigned: {new_domain[0]}\n"
                )

        if log_file:
            log_file.write("\n")
        if summary_file:
            summary_file.write("\n")

    return revised

def AC3(game, initial_queue=None, log_filename=None):
    global AC3_REVISIONS, AC3_PRUNED
    AC3_REVISIONS = 0
    AC3_PRUNED = 0

    q = deque()
    log_file = open(log_filename, "w") if log_filename else None
    summary_file = open(SUMMARY_FILENAME, "w")


    # Initialize queue
    if initial_queue is None:
        for Xi in game.cells:
            for Xj in get_nighbors(game, Xi):
                q.append((Xi, Xj))
    else:
        for pair in initial_queue:
            q.append(pair)

    # Process queue
    while q:
        Xi, Xj = q.popleft()
        if revise(game, Xi, Xj, log_file, summary_file):
            if len(Xi.domain) == 0:
                if log_file:
                    log_file.write("Domain wipe-out: failure.\n")
                summary_file.write("Domain wipe-out detected.\n")
                if log_file:
                    log_file.close()
                summary_file.close()
                return False

            for Xk in get_nighbors(game, Xi):
                if Xk is not Xj:
                    q.append((Xk, Xi))
                    
    # Summary footer
    summary_file.write("===== AC3 SUMMARY =====\n")
    summary_file.write(f"Total revisions: {AC3_REVISIONS}\n")
    summary_file.write(f"Total values pruned: {AC3_PRUNED}\n")

    if log_file:
        log_file.write("\n===== AC3 SUMMARY =====\n")
        log_file.write(f"Total revisions: {AC3_REVISIONS}\n")
        log_file.write(f"Total values pruned: {AC3_PRUNED}\n")
        log_file.close()

    summary_file.close()
    return True

def validate_value(board, row, col, value): # return bool (for gui)
    # Check row
    for j in range(9):
        if board[row][j] == value and j != col:
            return False
    
    # Check column
    for i in range(9):
        if board[i][col] == value and i != row:
            return False
    
    # Check 3x3 block
    block_r = (row // 3) * 3
    block_c = (col // 3) * 3
    for r in range(block_r, block_r + 3):
        for c in range(block_c, block_c + 3):
            if board[r][c] == value and (r, c) != (row, col):
                return False
    return True
    
def solve_with_ai(board):
    import time
    start = time.time()

    board = [[-1 if cell == 0 else cell for cell in row] for row in board]
    game = csp()
    game.set_values(board)
    initialize_domains_from_values(game)    

    ok = AC3(game, log_filename=LOG_FILENAME)
    
    if not ok:
        end = time.time()
        print(f"AI failed (AC3 contradiction). Time = {end - start:.4f} seconds")
        return [None, end - start]
   
    solved = backtrack(game)
    end = time.time()
    if not solved[0]:
        print(f"AI failed (no solution). Time = {end - start:.4f} seconds")
        return [None, end - start]
   

    print(f"AI solved puzzle in {end - start:.4f} seconds")

    return [solved[1], end - start]

def initialize_domains_from_values(game):
    for c in game.cells:
        r, col = c.pos
        v = game.values[r][col]
        if v != -1:
            c.set_domain([v])            # clue → domain = single value
        else:
            c.set_domain([1,2,3,4,5,6,7,8,9])   # empty cell → FULL domain RESET

def generate_random_puzzle(difficulty): # return values (for gui)
    ctr = 40
    if difficulty == 'Medium':
        ctr = 51
    elif difficulty == 'Hard':
        ctr = 61
    
    board = [[0 for _ in range(9)] for _ in range(9)]
    
    for i in range(0, 9, 3):
        nums = list(range(1, 10))
        random.shuffle(nums)
        for r in range(3):
            for c in range(3):
                board[i + r][i + c] = nums.pop()

    full_solution = None
    
    while full_solution is None:
        full_solution = solve_with_ai(board)[0]
    
    board = deepcopy(full_solution)
    
    while ctr > 0:
        row = random.randint(0, 8)
        col = random.randint(0, 8)

        if board[row][col] != 0:
            board[row][col] = 0
            ctr -= 1
            
    return board
from board import Board, Move
from typing import Literal

WHITE = 0
BLACK = 1
BAR = -1


Player = Literal[0] | Literal[1]
OptionalPlayer = Player | None

def bot(board: Board) -> Move: 
    """Returns the best move of the current board"""

    valid_moves = board.valid_moves()
    
    if not valid_moves:
        return Move([])
    
    if len(valid_moves) == 1:
        return valid_moves[0]
    
    best_score = -100
    best_move = valid_moves[0]
    
    for move in valid_moves:
        score = evaluate_move(board, move)
        
        if score > best_score:
            best_score = score
            best_move = move
    
    return best_move


def evaluate_move(board: Board, move: Move) -> int:
    """
    Returns a score representing the quality of the move. 
    The score is calculated based on the tokens at home, on the bar, both on the opponent's and yours; 
    the tokens alone, the safe tokens, the total distance of all the tokens at home, the longest wall and the wall of the last quadrant
    """
    new_board = board.play(move) 
    score = 0
    
    #number of tokens in the bar
    old_bar = board.bar(WHITE)
    new_bar = new_board.bar(WHITE) 
    if new_bar < old_bar:
        score += 20

    #number of tokens off the board
    old_off = board.off(WHITE) 
    new_off = new_board.off(WHITE) 
    score += (new_off - old_off) * 18
    
    #number of tokens in the opponent's bar
    old_opponent_bar = board.bar(BLACK)
    new_opponent_bar = new_board.bar(BLACK) 
    score += (new_opponent_bar - old_opponent_bar) * 12
    
    #number of single tokens
    old_single_tokens = single_tokens(board) 
    new_single_tokens = single_tokens(new_board) 
    score += (old_single_tokens - new_single_tokens) * 6

    #number of secure tokens (2 or + tokens in the same position)
    old_secure_tokens = secure_tokens(board) 
    new_secure_tokens = secure_tokens(new_board) 
    score += (new_secure_tokens - old_secure_tokens) * 10
    
    #distance of all tokens outside the board
    old_distance = distance_to_home(board) 
    new_distance = distance_to_home(new_board) 
    score += (old_distance - new_distance) * 4
    
    #longer token wall
    old_wall = longest_wall(board) 
    new_wall = longest_wall(new_board) 
    score += (new_wall - old_wall) * 7

    #wall of the last quadrant
    old_last_quadrant = last_quadrant(board) 
    new_last_quadrant = last_quadrant(board) 
    score += (new_last_quadrant - old_last_quadrant) * 12
    
    return score


def last_quadrant(board: Board) -> int:
    '''Returns the length of the wall of the last quadrant'''
    cells = board.cells()
    current_length = 0
    max_length = 0

    for i in range(18,24):
        if cells[i] >= 2: 
            current_length += 1
            if current_length > max_length:
                max_length = current_length
        else:
            current_length = 0
        
    return max_length

def longest_wall(board: Board) -> int:
    '''Returns the length of the longest sequence of consecutive occupied points'''
    cells = board.cells()
    current_length = 0
    max_length = 0
    
    for cell in cells:
        if cell >= 2:  
            current_length += 1
            if current_length > max_length:
                max_length = current_length
        else:
            current_length = 0
    
    return max_length

def distance_to_home(board: Board) -> int:
    '''Returns the total distance from tokens to home'''
    cells = board.cells()
    distance = 0
    
    for i in range(24):
        if cells[i] > 0: 
            distance += cells[i] * (24 - i)

    distance += board.bar(WHITE) * 25
    
    return distance


def secure_tokens(board: Board) -> int:
    '''Returns the number of safe points (2+ chips)'''
    cells = board.cells()
    tokens = 0
    
    for cell in cells:
        if cell >= 2: 
            tokens += 1
    
    return tokens


def single_tokens(board: Board) -> int:
    '''returns the number of vulnerable tokens'''
    cells = board.cells()
    tokens = 0
    
    for cell in cells:
        if cell == 1:
            tokens += 1
    
    return tokens
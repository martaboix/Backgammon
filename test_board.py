from board import Dice, Board, Move, Jump, DiceCup
from typing import Literal


WHITE = 0
BLACK = 1
BAR = -1


Player = Literal[0] | Literal[1]
OptionalPlayer = Player | None


def test_dicecup_roll():
    """Check DiceCup roll method generates valid dice"""
    seed = 12345  
    cup = DiceCup(seed)
    
    for _ in range(10): 
        dice = cup.roll()
        assert dice.is_valid(), f"Error: Invalid dice rolled {dice.die1}, {dice.die2}"
        assert 1 <= dice.die1 <= 6, f"Error: Die1 out of range {dice.die1}"
        assert 1 <= dice.die2 <= 6, f"Error: Die2 out of range {dice.die2}"

def test_dice_is_valid():
    """Check if dice.is_valid works"""
    assert Dice(1, 1).is_valid(), "Error: Valid dice (1,1) not recognized"
    assert Dice(6, 6).is_valid(), "Error: Valid dice (6,6) not recognized"
    assert Dice(1, 6).is_valid(), "Error: Valid dice (1,6) not recognized"
    assert Dice(6, 1).is_valid(), "Error: Valid dice (6,1) not recognized"
    assert not Dice(0, 1).is_valid(), "Error: Invalid dice (0,1) not detected"
    assert not Dice(1, 0).is_valid(), "Error: Invalid dice (1,0) not detected"
    assert not Dice(7, 1).is_valid(), "Error: Invalid dice (7,1) not detected"
    assert not Dice(1, 7).is_valid(), "Error: Invalid dice (1,7) not detected"


def test_dice_is_double():
    """Check if dice.is_double works"""
    assert Dice(1, 1).is_double(), "Error: Double dice (1,1) not recognized"
    assert Dice(6, 6).is_double(), "Error: Double dice (6,6) not recognized"
    assert not Dice(1, 2).is_double(), "Error: Non-double dice (1,2) incorrectly marked as double"
    assert not Dice(3, 4).is_double(), "Error: Non-double dice (3,4) incorrectly marked as double"


def test_board_cells():
    """Check if board.cells() works"""
    board = Board(Dice(3, 4))
    assert board.cells() == [2,0,0,0,0,-5,0,-3,0,0,0,5,-5,0,0,0,3,0,5,0,0,0,0,-2], "Error: Initial board state incorrect"
    assert board.cells() is not board.cells(), "Error: Cells method did not return a copy"


def test_board_cell():
    """Check if board.cell() works"""
    board = Board(Dice(3, 4))
    assert board.cell(0) == 2, "Error: Incorrect number of white tokens at start position"
    assert board.cell(5) == -5, "Error: Incorrect number of black tokens at start position"
    assert board.cell(11) == 5, "Error: Incorrect number of white tokens at position 11"
    assert board.cell(12) == -5, "Error: Incorrect number of black tokens at position 12"


def test_board_bar():
    """Check if board.bar() works"""
    board = Board(Dice(3, 4))
    assert board.bar(0) == 0, "Error: White bar should be empty at start"
    assert board.bar(1) == 0, "Error: Black bar should be empty at start"


def test_board_off():
    """Check if board.off() works"""
    board = Board(Dice(3, 4))
    assert board.off(0) == 0, "Error: White off tokens should be 0 at start"
    assert board.off(1) == 0, "Error: Black off tokens should be 0 at start"


def test_board_dice():
    """Check if board.dice() works"""
    board = Board(Dice(3, 4))
    assert board.dice().die1 == 3, "Error: First die value incorrect"
    assert board.dice().die2 == 4, "Error: Second die value incorrect"

def test_board_current_game_over_white():
    """Check if board.current(), board.over() and board.winner() work (White wins)"""
    board = Board(Dice(3, 4), cells=[-6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0])
    
    assert board.current() is None, "Error: Current should be None when game is over"
    assert board.over(), "Error: Game should be over"
    assert board.winner() == WHITE, "Error: White should be the winner"

def test_board_current_game_over_black():
    """Check if board.current(), board.over() and board.winner() work (Black wins)"""
    board = Board(Dice(3, 4), cells=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,5,9])
    
    assert board.current() is None, "Error: Current should be None when game is over"
    assert board.over(), "Error: Game should be over"
    assert board.winner() == BLACK, "Error: Black should be the winner"

def test_board_flip():
    """Check if board.flip() works"""
    board = Board(Dice(3, 4))
    flipped = board.flip()
    assert flipped.cells() == [2,0,0,0,0,-5,0,-3,0,0,0,5,-5,0,0,0,3,0,5,0,0,0,0,-2], "Error: Flipped board state incorrect"


def test_board_copy():
    """Check if board.copy() works"""
    board = Board(Dice(3, 4))
    board_copy = board.copy()
    assert board.cells() == board_copy.cells(), "Error: Copied board cells should match original"
    assert board.cells() is not board_copy.cells(), "Error: Copy should be a new object"


def test_valid_moves():
    """Check if board.valid_moves() works"""
    board = Board(Dice(3, 4))
    
    valid_moves = board.valid_moves()
    assert len(valid_moves) > 0, "Error: No valid moves found"

    for move in valid_moves:
        assert isinstance(move, Move), "Error: Invalid move type, move should be a Move" #check the class
        assert len(move.jumps) > 0, "Error: Move should have at least one jump"


def test_valid_moves1():
    """Check if board.valid_moves() works if there are tokens on the bar"""
    dice = Dice(3, 4)
    board = Board(dice, cells=[0,0,0,0,0,-1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0], barW=2)
    
    valid_moves = board.valid_moves()
    
    assert len(valid_moves) > 0, "Error: No valid moves found from bar"
    for move in valid_moves:
        bar_jumps = [jump for jump in move.jumps if jump.point == -1]
        assert len(bar_jumps) > 0, "Error: Move should include bar jump"
        assert all(jump.pips in [3, 4] for jump in bar_jumps), "Error: Bar moves should use available dice"


def test_valid_moves2():
    """check if board.valid_moves() works when capturing a black token from the bar"""
    board = Board(Dice(1, 1), cells=[-1,0,0,5,0,-5,0,-3,0,4,0,-6,0,0,0,0,2,0,0,0,0,0,0,2], barW=1)
    
    valid_moves = board.valid_moves()
    
    assert len(valid_moves) > 0, "Error: No valid moves found from bar"
    
    bar_to_black_token_moves = [
        move for move in valid_moves 
        if any(jump.point == -1 and jump.pips + -1 == 0 for jump in move.jumps)
    ]
    
    assert len(bar_to_black_token_moves) > 0, "Error: No moves to point with single black token"

def test_valid_moves3():
    """checks if board.valid_moves() works if it can move a token to home"""
    board = Board(Dice(3, 6), cells= [-2,0,0,0,0,-5,0,-3,0,0,0,-5,0,0,0,0,0,0,0,0,5,5,4,2])
    
    valid_moves = board.valid_moves()
    
    off_moves = [move for move in valid_moves 
        if any(jump.point + jump.pips > 24 for jump in move.jumps)]
    
    assert len(off_moves) > 0, "Error: No moves bearing off over position 24"

def test_board_is_valid_move():
    """Check if board.is_valid_move() works"""
    board = Board(Dice(3, 4))
    valid_moves = board.valid_moves()
    assert len(valid_moves) > 0, "Error: No valid moves found"
    first_move = valid_moves[0]
    assert board.is_valid_move(first_move), "Error: Valid move not recognized"


def test_board_play():
    """Check if board.play() works"""
    board = Board(Dice(3, 4),cells= [-2,0,0,0,0,0,0,-3,0,0,0,-5,0,0,0,0,0,0,0,0,5,5,0,0])
    
    valid_moves = board.valid_moves()
    assert len(valid_moves) > 0, "Error: No valid moves found"
    
    first_move = valid_moves[0]
    new_board = board.play(first_move)
    
    assert new_board is not board, "Error: Play should return a new board object"
    assert new_board.cells() != board.cells(), "Error: Board state should change after play"

def test_is_valid_move_bar():
    """Check if board.is_valid_move() works if there are tokens on the bar and I can make others moves"""
    board = Board(Dice(3, 4),cells= [-2,0,0,0,0,0,0,-3,0,0,0,-5,0,0,0,0,0,0,0,0,5,5,0,0], barW=2)

    move1 = Move([Jump(-1, 3), Jump(0, 5)])
    assert not board.is_valid_move(move1), "Move should be invalid when bar moves do not match bar count"
    
    move2 = Move([Jump(-1, 3),Jump(0, 5),Jump(-1, 4)])
    assert not board.is_valid_move(move2), "Move should be invalid when bar moves are not consecutive"

def test_board_next():
    """Check if board.next() works"""
    dice = Dice(3, 4)
    board = Board(dice, turn=1)
    
    next_dice = Dice(2, 2)
    next_board = board.next(next_dice)
    
    assert next_board.turn() == 2, "Error: Turn number not incremented correctly"
    assert next_board.dice().die1 == 2, "Error: First die not set correctly"
    assert next_board.dice().die2 == 2, "Error: Second die not set correctly"


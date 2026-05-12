from board import Board, DiceCup, Move
from bot import bot, last_quadrant,longest_wall,distance_to_home,secure_tokens,single_tokens, evaluate_move
from typing import Literal


WHITE = 0
BLACK = 1
BAR = -1


Player = Literal[0] | Literal[1]
OptionalPlayer = Player | None

def test_bot_vs_bot():
    """check that bot vs bot works"""
    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    assert not board.over(), "Error: Game should not be over at start"

    while not board.over():
        white_move = bot(board)
        assert white_move is not None, "Error: White bot must return a valid move"
        board = board.play(white_move)
        board = board.next(cup.roll())
        if not board.over():
            board = board.flip()
            black_move = bot(board)
            assert black_move is not None, "Error: Black bot must return a valid move"
            board = board.play(black_move)
            board = board.flip()
            board = board.next(cup.roll())

    assert board.over(), "Error: Game should complete"
    assert board.winner() in [WHITE, BLACK], "Error: There must be a winner"

def test_bot_valid_moves():
    """Check that the bot generates valid movements"""
    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    
    white_move = bot(board)
    assert white_move is not None, "Error: White bot must return a move"
    assert white_move in board.valid_moves(), "Error: Bot move must be valid"
    
    board = board.flip()
    black_move = bot(board)
    assert black_move is not None, "Error: Black bot must return a move"
    assert black_move in board.valid_moves(), "Error: Bot move must be valid"


def test_bot():
    """Check that the bot is working"""
    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    
    move = bot(board)
    
    assert move is not None, "Error: Bot must return a move"

def test_evaluation_functions():
    """Check that last_quadrant(), longest_wall(), distance_to_home(), secure_tokens() and single_tokens() work"""
    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    
    quadrant_count = last_quadrant(board)
    assert isinstance(quadrant_count,int), "Error: last_quadrant must return an integer"  #check the class
    
    wall_length = longest_wall(board)
    assert isinstance(wall_length ,int), "Error: longest_wall must return an integer" 
    
    distance = distance_to_home(board)
    assert isinstance(distance, int), "Error: distance_to_home must return an integer" 
    
    secure_count = secure_tokens(board)
    assert isinstance(secure_count,int), "Error: secure_tokens must return an integer" 
    
    single_count = single_tokens(board)
    assert isinstance(single_count,int), "Error: single_tokens must return an integer" 

def test_evaluate():
    """Check if evaluate_move() works"""
    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    valid_moves = board.valid_moves()
    
    move_scores: list[tuple[Move,int]] = []
    for move in valid_moves:
        score = evaluate_move(board, move)
        move_scores.append((move, score))
    
    assert len(move_scores) > 0, "Error: There must be scores for the moves."

def test_bot_determinism():
    """Check that the bot is deterministic with the same seed"""
    seed = 123456
    cup1 = DiceCup(seed)
    cup2 = DiceCup(seed)
    
    board1 = Board(cup1.roll())
    board2 = Board(cup2.roll())
    
    move1 = bot(board1)
    move2 = bot(board2)
    
    assert move1 == move2, "Error: The bot must be deterministic with the same seed"



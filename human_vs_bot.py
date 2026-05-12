from board import Board, WHITE, DiceCup 
from show import show
from human_vs_human import read_move, write_move
from bot import bot

def main() -> None:
    """Play a game of human vs bot""" 

    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    show(board)
    while not board.over():
        print("White move?")
        move = read_move(board)
        board = board.play(move)
        board = board.next(cup.roll())
        show(board)
        if not board.over():
            board = board.flip()
            move = bot(board)
            print(f'BOT:')
            write_move(move)
            board = board.play(move)
            board = board.flip()
            board = board.next(cup.roll())
            show(board)
    print(f"Winner: {'W' if board.winner() == WHITE else 'B'}")
    print(f"Seed: {seed}")

if __name__ == '__main__':
    main() 
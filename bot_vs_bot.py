from board import Board, WHITE, DiceCup 
from show import show,draw
from bot import bot
from human_vs_human import write_move
from time import sleep


def main() -> None:
    """Play a game of bot vs bot""" 

    seed = 123456
    cup = DiceCup(seed)
    board = Board(cup.roll())
    show(board)
    while not board.over():
        move = bot(board)
        print(f'WHITE BOT:')
        write_move(move)
        print()
        board = board.play(move)
        board = board.next(cup.roll())
        show(board)
        draw(board, "backgammon.png")
        sleep(1)
        if not board.over():
            board = board.flip()
            move = bot(board)
            print(f'BLACK BOT:')
            write_move(move)
            print()
            board = board.play(move)
            board = board.flip()
            board = board.next(cup.roll())
            show(board)
            draw(board, "backgammon.png")
            sleep(1)
    print(f"Winner: {'W' if board.winner() == WHITE else 'B'}")
    print(f"Seed: {seed}")

if __name__ == '__main__':
    main() 


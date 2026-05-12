from board import Board, WHITE, DiceCup, Move, Jump 
from show import show
import sys

def read_move(board:Board) -> Move:
    """read the move you want to make"""
    moves: list[Jump] = []
    
    print("Enter the moves in 'position dice' format (one for each line) and press Enter without typing anything to finish")
    print("POSITION must be -1 (BAR) or a number between 1 and 24")
    print("the DICE must be a number between 1 and 6")

    while True:
        try:
            line = sys.stdin.readline().strip()
            
            if not line: 
                break
            
            parts = line.split()
            if len(parts) == 1 and parts[0] == 'moves':
                print(f'These are all the moves you can do:')
                board.write_valid_moves()
                continue

            elif len(parts) != 2:
                print(f"Invalid input. You must enter a position and a die separated by a space. These are the available moves:")
                board.write_valid_moves()
                continue
            
            try:
                point, pips = map(int, parts)
            except ValueError:
                print("Invalid input. You must enter two numbers, a position -1 (BAR) or 1 to 24) and a die (1 to 6)")
                continue
            
            if not (point == -1 or 0 < point <= 24):
                print("Invalid input. Position must be -1 (BAR) or between 1 and 24")
                continue

                
            if not (1 <= pips <= 6):
                print("Invalid input. The die must be between 1 and 6")
                continue
            if point == -1:
                moves.append(Jump(point, pips))
            else:
                moves.append(Jump(point-1, pips))

        except ValueError as e: 
            print(f"Error: {e}") 

    if moves:
        if not Move(moves) in board.valid_moves(): 
                print("Invalid input. The move you want to do not is valid. Please try again from the beginning. These are all the moves you can make:")
                board.write_valid_moves()
                moves =  []
                return read_move(board)
        else:
            print(f"Move done:")
            write_move(Move(moves))
    else:
        print("You have not entered any moves")
    
    return Move(moves)

def write_move(move:Move)-> None:
    """Write the move"""
    for jump in move.jumps:
        if jump.point == -1:
            print(f'BAR -> {jump.point+jump.pips+1} (die:{jump.pips})',sep=",",end=' ')
        elif jump.point + jump.pips >= 24:
            print(f'{jump.point+1} -> HOME (die:{jump.pips})',sep=",",end=' ')
        else:
            print(f'{jump.point+1} -> {jump.point+jump.pips+1} (die:{jump.pips})',sep=",",end=' ')
    print()


def main() -> None:
    """Play a game of human vs human""" 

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
            print("Black move?")
            board = board.flip()
            move = read_move(board)
            board = board.play(move)
            board = board.flip()
            board = board.next(cup.roll())
            show(board)

    print(f"Winner: {'W' if board.winner() == WHITE else 'B'}")
    print(f"Seed: {seed}")

if __name__ == '__main__':
    main() 
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal


WHITE = 0
BLACK = 1
BAR = -1


Player = Literal[0] | Literal[1]
OptionalPlayer = Player | None


@dataclass
class Dice:

    die1: int  # 1..6
    die2: int  # 1..6

    def copy(self) -> Dice:
        return Dice(self.die1, self.die2)

    def is_double(self) -> bool:
        return self.die1 == self.die2

    def is_valid(self) -> bool:

        return 1 <= self.die1 <= 6 and 1 <= self.die2 <= 6


class DiceCup:

    _a = 1664525
    _c = 1013904223
    _m = 2**32
    _seed: int

    def __init__(self, seed: int):
        self._seed = seed
 
    def roll(self) -> Dice:
        return Dice((self._next() % 1009) % 6 + 1, (self._next() % 1009) % 6 + 1)

    def _next(self) -> int:
        self._seed = (self._a * self._seed + self._c) % self._m
        return self._seed

@dataclass
class Jump:

    point: int  # 0..23 | -1 (bar)
    pips: int  # 1..6


@dataclass
class Move:

    jumps: list[Jump]  # length 0-4


class Board:
    '''A class to represent the board'''

    #Private attributes to represent a board:
    _cells: list[int] #represents the state of the board
    _dice: Dice #the current dice
    _turn: int #shift number
    _bar: list[int] #tokens captured by each player
    _off: list[int] #tokens that each player has removed from the board | bear off

    def __init__(self, dice: Dice, turn: int = 1, cells: list[int] | None = None, barW: int = 0, barB: int = 0) -> None:
        """"Constructor that initializes the board with the dice, the turn number, the state of the cells, and the number of tokens on the bar for each player"""
        self._dice = dice
        self._turn = turn
        if cells is not None:
            self._cells = cells.copy()
        else:
            self._cells = [2,0,0,0,0,-5,0,-3,0,0,0,5,-5,0,0,0,3,0,5,0,0,0,0,-2]
        self._bar = [barW, barB]
        if cells is not None:
            self._off = [15 - sum([tokens for tokens in cells if tokens >0])- barW, 15 - sum([-tokens for tokens in cells if tokens <0])-barB]
        else:
            self._off = [0,0]


    def copy(self) -> Board:
        """Creates a copy of the current board"""
        return Board(self._dice.copy(),self._turn,self._cells.copy(),self._bar[WHITE],self._bar[BLACK])
    
    def flip(self) -> Board:
        """Returns a new board where the perspective is flipped, swapping the positions of the tokens, bar counts, and off counts"""
        return Board(self._dice.copy(), self._turn,[-i for i in self._cells[::-1]], self._bar[BLACK], self._bar[WHITE])

    def cells(self) -> list[int]:
        """Returns a copy of the current board cells"""
        return self._cells.copy()

    def cell(self, i: int) -> int:
        """Returns the number of tokens in cell i. If the number is positive, the tokens is WHITE, on the other hand, if it is negative, it is BLACK"""
        return self._cells[i]

    def bar(self, player: Player) -> int:
        """Return the number of tokens the given player has on the bar. Player is 0 (white) or 1 (black) """
        return self._bar[player]

    def off(self, player: Player) -> int:
        """Returns the number of tokens a player has removed from the board"""
        return self._off[player]

    def dice(self) -> Dice:
        """Returns the values of the two dice rolled for the current turn"""
        return self._dice

    def turn(self) -> int:
        """Returns the current turn number"""
        return self._turn

    def current(self) -> OptionalPlayer:
        """Returns the player who has the current turn, or None if the game is over. Player is a literal 0 (white) or 1 (black)"""
        if self.over():
            return None
        else:
            if self.turn() % 2 == 0:
                return BLACK
            else:
                return WHITE
            
    def winner(self) -> OptionalPlayer:
        """Returns the player who has won the game, or None if there is no winner yet"""  
        if self.off(WHITE) == 15:
            return WHITE
        elif self.off(BLACK) == 15:
            return BLACK
        else:
            return None

    def over(self) -> bool:
        """Returns True if the game is over, otherwise returns False"""
        return self.winner() is not None

    def _generate_moves_recursive(self, cells: list[int], dices: list[int], Valid_moves: list[Move], bar: int, jumps: list[Jump]) -> None:
        """Generates valid moves recursively based on the state of the board, dice, bar, and jumps"""
        #base case - all the dice have already been used
        if not dices:
            if jumps: 
                Valid_moves.append(Move(jumps))
            return
        
        
        die = dices[0] #die for this iteration
        next_dice = dices[1:] if len(dices) > 1 else [] #dice for future iterations
        
        #case 1 - There are tokens on the bar
        if bar > 0:
            new_position = -1 + die
            if 0 <= new_position <= 5 and cells[new_position] >= -1: 
                cells_copy = cells.copy()
                new_bar = bar - 1

                if cells_copy[new_position] == -1:
                    cells_copy[new_position] = 1
                else:
                    cells_copy[new_position] += 1
                
                new_jump = Jump(BAR, die)
                new_jumps = jumps + [new_jump]
                self._generate_moves_recursive(cells_copy, next_dice, Valid_moves, new_bar, new_jumps)
                
        
        #case 2 - no tokens at the bar
        else:
            #case 2.1 - moving the tokens on the board
            for i in range(24):
                if cells[i] > 0: 
                    new_position = i + die
                    #case 2.1: moving the tokens within the board
                    if 0 <= new_position < 24 and cells[new_position] >= -1:
                        cells_copy = cells.copy()
                        cells_copy[i] -= 1
                        
                        if cells_copy[new_position] == -1:
                            cells_copy[new_position] = 1
                        else:
                            cells_copy[new_position] += 1
                        
                        new_jump = Jump(i, die)
                        new_jumps = jumps + [new_jump]
                        self._generate_moves_recursive(cells_copy, next_dice, Valid_moves, bar, new_jumps)
            
            #case 2.2 - moving the tokens out the board (bearing off)
            if self._all_last_quadrant(cells):
                for i in range(18, 24):
                    if cells[i] > 0: 
                        #case 2.2.1 - exact movement off the board
                        if i + die == 24:
                            cells_copy = cells.copy()
                            cells_copy[i] -= 1
                            
                            new_jump = Jump(i, die)
                            new_jumps = jumps + [new_jump]
                            self._generate_moves_recursive(cells_copy, next_dice, Valid_moves, bar, new_jumps)
                        
                        #case 2.2.2 - movement with greater value (only if there are no tokens in previous positions)
                        elif i + die > 24 and self._tokens_last_quadrant(i, cells):
                            cells_copy = cells.copy()
                            cells_copy[i] -= 1
                            
                            new_jump = Jump(i, die)
                            new_jumps = jumps + [new_jump]
                            self._generate_moves_recursive(cells_copy, next_dice, Valid_moves, bar, new_jumps)
        
        if jumps:
            Valid_moves.append(Move(jumps))


    def _tokens_last_quadrant(self, i:int, cells: list[int]) -> bool:
        """Returns True if all your tokens are in a position after the token that is in i, otherwise returns False"""
        for j in range(18,i):
            if cells[j] >0:
                return False
        return True
            
    def _all_last_quadrant(self, cells: list[int]) -> bool:
        """Returns True if all your tokens are in the last quadrant, otherwise returns False"""
        for i in range(18):
            if cells[i] >0:
                return False
        return True
   
    def valid_moves(self) -> list[Move]:
        "Returns a list of all possible valid moves for the current player based on the current state of the board and dice roll."
        Valid_moves: list[Move] = []
        dices = [self.dice().die1,self.dice().die2]
        if not self.over():
            
            if len(dices) == 2 and dices[0] == dices[1]: #double dice
                dices = [dices[0]] * 4
        
            cells_copy = self.cells()
            bar = self.bar(WHITE)
            self._generate_moves_recursive(cells_copy, dices, Valid_moves, bar, [])
            if len(dices) == 2:
                self._generate_moves_recursive(cells_copy, dices[::-1], Valid_moves, bar, [])
            
            if Valid_moves:
                max_jumps = max(len(move.jumps) for move in Valid_moves)
                Valid_moves[:] = [move for move in Valid_moves if len(move.jumps) == max_jumps]
            
        return Valid_moves
    

    def is_valid_move(self, move: Move) -> bool:
        '''Returns True if the movement is valid, otherwise returns False'''
        bar = self.bar(WHITE)
        bar_move = [jump for jump in move.jumps if jump.point ==-1]
        if len(bar_move) > bar or (0 < bar <= len(move.jumps) and len(bar_move) != bar):
            return False
    
        if 0< bar < len(move.jumps): 
            moves = 0
            for jump in move.jumps:
                if jump.point == -1:
                    moves +=1
                else:
                    if moves != bar:
                        return False   

        if move in self.valid_moves():
            return True
        else:
            return False

    def play(self, move: Move) -> Board:
        """Returns the board resulting from applying a move to the current board"""
        board = self.copy()
        if self.is_valid_move(move):
            for jump in move.jumps:
                #remove the initial tokens
                if jump.point == -1:
                    board._bar[WHITE] -=1
                else:
                    board._cells[jump.point] -=1
                #add the new tokens
                if jump.point+jump.pips>=24:
                    board._off[WHITE] +=1
                elif board._cells[jump.point + jump.pips] == -1:
                    board._cells[jump.point + jump.pips] = 1 
                    board._bar[BLACK] +=1
                else: 
                    board._cells[jump.point + jump.pips] +=1
        return board

    def next(self, dice: Dice) -> Board:
        """Returns a board with the following dice and player ready for the next turn"""
        board = self.copy()
        board._dice = dice
        board._turn +=1
        return board
    

    def write_valid_moves(self)->None: #pragma: no cover
        '''Write all valid moves'''
        valid_moves = self.valid_moves()
        for move in valid_moves:
            print('Move:',end=' ')
            for jump in move.jumps:
                if jump.point == BAR:
                    print(f'BAR -> {jump.point+jump.pips+1} (die:{jump.pips})',sep=",",end=' ')
                elif jump.point + jump.pips >= 24:
                    print(f'{jump.point+1} -> HOME (die:{jump.pips})',sep=",",end=' ')
                else:
                    print(f'{jump.point+1} -> {jump.point+jump.pips+1} (die:{jump.pips})',sep=",",end=' ')
            print()


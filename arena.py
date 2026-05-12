import pickle
import uuid
from board import Board, Move, DiceCup
from typing import Literal
import random

class User:
    '''A class to represent a user'''

    #private attributes to represent a user:
    _username: str #represents the name of the user
    _user_id: uuid.UUID  #represents the identifier of the user
    _games_won: int #represents the games won
    _games_played: int #represents the games played

    def __init__(self, username: str, id: uuid.UUID | None = None, games_won: int = 0, games_played: int = 0):
        """"Constructor that initializes the user with the user's ID, username, games won, games played and user's connection status"""
        self._username = username
        self._user_id = id if id is not None else uuid.uuid4()
        self._games_won = games_won
        self._games_played = games_played

    def id(self) -> uuid.UUID:
        '''Returns the user's ID'''
        return self._user_id
    
    def username(self) -> str:
        '''Returns the user's name'''
        return self._username

    def games_won(self) -> int:
        '''Returns the number of the games user won'''
        return self._games_won
        
    def games_played(self) -> int:
        '''Returns the number of the games user played'''
        return self._games_played

    def win_game(self):
        """Increment both games won and games played"""
        self._games_won += 1
        self._games_played += 1
        
    def lose_game(self):
        """Increment only games played"""
        self._games_played += 1
        
    def win_percentage(self) -> float:
        """Return the percentage of games won"""
        if self.games_played() == 0:
            return 0
        return (self.games_won() / self.games_played()) * 100


WHITE = 0
BLACK = 1
BAR = -1


Player = Literal[0] | Literal[1]
OptionalUser = User | None


class Game:
    """A class to represent a game"""

    #private attributes to represent a game:
    _user1: User #represents the user 1
    _user2: User  #represents the user 2
    _board: Board  #represents the current board
    _game_id: uuid.UUID  #represents the identifier of the game
    _moves: list[Move]  #represents the list of movements made so far
    _seed: int #represents the game's seed
    

    def __init__(self, user1: User, user2: User, current_board: Board, id: uuid.UUID | None = None, moves: list[Move] = [], seed: int  | None = None):
        """"Constructor that initializes the game with the game ID, player names, current board, and moves made so far"""
        self._game_id = id if id is not None else uuid.uuid4()
        self._user1 = user1
        self._user2 = user2
        self._board = current_board
        self._moves = moves
        self._seed = seed if seed is not None else random.randint(100000,999999)
        

    def id(self) -> uuid.UUID:
        '''Returns the game's ID'''
        return self._game_id
        
    def user1(self) -> User:
        '''Returns the user 1'''
        return self._user1
    
    def user2(self) -> User:
        '''Returns the user 2'''
        return self._user2    

    def board(self) -> Board:
        '''Returns the current board'''
        return self._board
    
    def moves(self) -> list[Move]:
        '''Returns the list of movements made so far'''
        return self._moves.copy()
    
    def seed(self) -> int:
        '''Returns the game's seed'''
        return self._seed

    def current_player(self) -> OptionalUser:
        """Returns the user whose turn it is to play, or None if the game is over"""
        if self.board().current() == WHITE:
            return self.user1()
        elif self.board().current() == BLACK:
            return self.user2()
        else:
            return None
    
    def apply_move(self, move: Move)-> None:
        """Apply a move to the game"""
        self._board = self.board().play(move)
        self.moves().append(move)
        if self.board().turn() %2==0:
            self._board = self._board.flip()
        
        if not self._board.over():
            dice_cup = DiceCup(self.seed())
            new_dice = dice_cup.roll()
            if self.board().turn() %2 != 0:
                self._board = self._board.flip()
            self._board = self._board.next(new_dice)


        else:
            if self.board().winner() == WHITE: #user1
                self.user1().win_game()
                self.user2().lose_game()
            else: #user2 
                self.user2().win_game()
                self.user1().lose_game()
    
OptionalGame = Game | None

class Arena:
    """A class to represent the arena, which allows you to manage users and their games"""

    #private attributes to represent the arena:
    _users: dict[uuid.UUID, User] #represents registered users
    _games: dict[uuid.UUID, Game] #represent the games
    _users_playing: list[User]  #represents users who are playing
    _connected_users: list[User] #represents logged in users

    def __init__(self, users: dict[uuid.UUID,User] = {}, games: dict[uuid.UUID,Game] = {}, users_playing: list[User] = [], connected_users: list[User] = [] ):
        """"Constructor that initializes the arena with registered users and users who are playing"""
        self._users = users.copy()
        self._games = games.copy()
        self._users_playing = users_playing.copy()
        self._connected_users = connected_users.copy()

    def users(self) -> dict[uuid.UUID ,User]:
        """Returns a dictionary with all registered users"""
        return self._users.copy()
    
    def games(self) -> dict[uuid.UUID ,Game]:
        '''Returns a dictionary with all the games that have been played or are being played'''
        return self._games.copy()
    
    def users_playing(self) -> list[User]:
        """Returns the list of users who are playing"""
        return self._users_playing.copy()

    def connected_users(self) -> list[User]:
        """Returns a list of all connected users"""
        return self._connected_users.copy()

    def register_user(self, username:str) -> User:
        """Register a new user and returns it"""
        user = User(username)
        self._users[user.id()]= user
        return user
    
    def unregister_user(self, user: User) -> None:
        """Unsubscribe a user if they are not playing any game"""
        if user.id() in self.users() and user not in self.users_playing():
            del self._users[user.id()]
    
    def login(self, user: User) -> None:
        """Connect a user to the backgammon"""
        if user not in self.connected_users():
            self._connected_users.append(user)
    
    def logout(self, user:User)->None:
        """Disconnect a user from the backgammon"""
        if user.id() in self.users() and user in self.connected_users():
            self._connected_users.remove(user)
    
    def find_user_by_id(self, user_id:uuid.UUID ) -> OptionalUser:
        """Returns a user by their ID. If they are not registered, it returns None"""
        
        return self.users().get(user_id,None)
    
    def find_user_by_username(self, username:str) -> list[User]:
        """Returns a list of users that match the username. If there is no matching username, returns None"""
        return [user for user in self.users().values() if username == user.username()]
    
    def create_game(self, user1_id: uuid.UUID , user2_id: uuid.UUID ) -> OptionalGame:
        """Returns a new game between two users"""

        if user1_id == user2_id:
            return None
        
        user1 = self.users()[user1_id]
        user2 = self.users()[user2_id]

        if user1_id in self.users() and user2_id in self.users():
            if user1 in self.connected_users() and user2 in self.connected_users():
                if user1 not in self.users_playing() and user2 not in self.users_playing():
                    game_seed = random.randint(100000,999999)
                    dice = DiceCup(game_seed).roll()
                    game = Game(user1, user2, Board(dice), seed=game_seed)
                    self._users_playing.extend([user1, user2])
                    self._games[game.id()] = game
                    return game
                
        return None
    

    def apply_move(self, game_id: uuid.UUID , user_id: uuid.UUID , move: Move) -> None:
        """Apply a move to a game"""

        if game_id in self.games():

            game = self.games()[game_id]
            if game.current_player():
                user = game.current_player()
                assert user is not None
                if user.id() == user_id:
                    game.apply_move(move)
        
            if game.board().over(): 
                self._users_playing.remove(game.user1())
                self._users_playing.remove(game.user2())
        

    def user_games(self, user_id: uuid.UUID ) -> list[Game]:
        """Returns the list of all games for a user"""
        if user_id not in self.users():  
            return []
        
        user = self.users()[user_id]
        return [game for game in self.games().values() if game.user1() == user or game.user2() == user]

    def user_game(self, user_id: uuid.UUID , game_id: uuid.UUID ) -> tuple[Game | None, int | None]:
        """Returns a specific game from a user. If it is finished, it also returns the seed"""

        game = self.games()[game_id]
        user = self.users()[user_id]
        
        if game.user1() != user and game.user2() != user:
            return None, None
        if game.board().over():
            return game, game.seed()
        return None, None

    def ranking(self) -> list[User]:
        """Returns the ranking of users sorted by percentage of games won"""

        users_list = list(self.users().values())  
        users_list.sort(key=lambda user: user.win_percentage(), reverse=True)
        return users_list
    
    def user_position_in_ranking(self, user: User) -> int |None:
        """Returns a user's position in the ranking. Returns None if not registered"""
        ranking = self.ranking()

        for position, users in enumerate(ranking):
            if users == user:
                return position + 1
        return None
    
    def information(self, user: User) -> str:
        """Retorna una representació en string de l'usuari."""
        if user.id() not in self.users():
            return "unregistered user"
        
        return (f'id: {user.id()}, username: {user.username()}, wins:{user.games_won()}, wins percentage: {user.win_percentage()} played: {user.games_played()}, ranking: {self.user_position_in_ranking(user)}/{len(self.users())}')
    
    def save_to_file(self, filename:str) -> bool:
        """Save the current state of the Arena to a file"""
        try:
            with open(filename, 'wb') as file:
                pickle.dump(self, file)
            return True
        except Exception:
            return False
    
    @staticmethod
    def load_from_file(filename:str):
        """Loads the Arena state from a file"""
        try:
            with open(filename, 'rb') as file:
                return pickle.load(file)
        except Exception:
            return None

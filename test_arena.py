import pytest
import uuid
from board import Board, Move, Dice, Jump
from arena import Arena, User, Game


def test_user_creation():
    """Check if User class creation works"""
    user_id = uuid.uuid4()
    user = User("Jordi", user_id)
    
    assert user.username() == "Jordi", "Error: User name not set correctly"
    assert user.id() == user_id, "Error: User ID not set correctly"
    assert user.games_won() == 0, "Error: Initial games won not zero"
    assert user.games_played() == 0, "Error: Initial games played not zero"
    assert user.win_percentage() == 0, "Error: Iitial games played not zero"

def test_user_game1():
    """Check if user.win_game() and user.lose_game() work"""
    user = User("TestUser")
    
    user.win_game()
    assert user.games_won() == 1, "Error: Games won not incremented"
    assert user.games_played() == 1, "Error: Games played not incremented"
    assert user.win_percentage() == 100, "Error: Win percentage calculation incorrect"
    
    user.lose_game()
    assert user.games_won() == 1, "Error: Games won incorrectly changed"
    assert user.games_played() == 2, "Error: Games played not incremented"
    assert user.win_percentage() == 50, "Error: Win percentage calculation incorrect"

def test_user_game2():
    """Check if arena.user_game() works"""
    arena = Arena()
    user1 = arena.register_user("USER1")
    user2 = arena.register_user("USER2")
    arena.login(user1)
    arena.login(user2)
    game = arena.create_game(user1.id(), user2.id())
    
    non_existent_game_id = uuid.uuid4()
    with pytest.raises(KeyError):
        arena.user_game(user1.id(), non_existent_game_id)
    
    non_existent_user_id = uuid.uuid4()
    with pytest.raises(KeyError):
        assert game is not None
        arena.user_game(non_existent_user_id, game.id())

def test_arena_user_management():
    """Check if arena.register_user(), arena.unregister_user(), arena.login() and arena.logout() work"""
    arena = Arena()
    
    user = arena.register_user("TestUser")
    assert user.id() in arena.users(), "Error: User not registered correctly"
    
    arena.login(user)
    assert user in arena.connected_users(), "Error: User not in connected users list"
    
    arena.login(user)
    assert user in arena.connected_users(), "Error: User connection state changed unexpectedlyt"
   
    arena.logout(user)
    assert user not in arena.connected_users(), "Error: User not logged out"
    
    arena.unregister_user(user)
    assert user.id() not in arena.users(), "Error: User not unregistered"

def test_arena_create_game():
    """Check if arena.create_game() works"""
    arena = Arena()
    
    user1 = arena.register_user("User1")
    user2 = arena.register_user("User2")
    arena.login(user1)
    arena.login(user2)
    
    game = arena.create_game(user1.id(), user2.id())
    assert game is not None, "Error: Game not created"
    assert game.id() in arena.games(), "Error: Game not added to Arena games"
    assert user1 in arena.users_playing(), "Error: User1 not added to playing users"
    assert user2 in arena.users_playing(), "Error: User2 not added to playing users"

def test_arena_create_game2():
    """Check if arena.create_game() works"""
    arena = Arena()
    user1 = arena.register_user("User1")
    user2 = arena.register_user("User2")
    arena.login(user1)
    arena.login(user2)
    
    same_user_game = arena.create_game(user1.id(), user1.id())
    assert same_user_game is None, "Error: Game created with same user ID"
    
    game = arena.create_game(user1.id(), user2.id())
    assert game is not None, "Error: Game not created for connected, non-playing users"
    
    duplicate_game = arena.create_game(user1.id(), user2.id())
    assert duplicate_game is None, "Error: Game created for users already playing"
    
    arena.logout(user1)
    disconnected_game = arena.create_game(user1.id(), user2.id())
    assert disconnected_game is None, "Error: Game created with disconnected user"


def test_arena_ranking():
    """Check if arena.ranking() works 1"""
    arena = Arena()
    user1 = arena.register_user("User1")
    user2 = arena.register_user("User2")

    user1.win_game() 
    user1.win_game()
    
    user2.win_game()  
    user2.lose_game()
    
    ranking = arena.ranking()
    assert ranking[0] == user1, "Error: Ranking not sorted correctly"
    assert arena.user_position_in_ranking(user1) == 1, "Error: User position incorrect"
    assert arena.user_position_in_ranking(user2) == 2, "Error: User position incorrect"

def test_arena_ranking2():
    """Check if arena.ranking() works"""
    arena = Arena()
    user1 = arena.register_user("User1")
    user2 = arena.register_user("User2")

    user1.win_game()
    user1.win_game()
    
    user2.win_game()
    user2.lose_game()

    ranking = arena.ranking()
    assert ranking[0] == user1, "Error: Ranking not sorted correctly"

    user1_pos = arena.user_position_in_ranking(user1)
    assert user1_pos == 1, "User position incorrect"

    non_registered = User("NonRegistered")
    non_reg_pos = arena.user_position_in_ranking(non_registered)
    assert non_reg_pos is None, "Error: Position returned for non-registered user"


def test_arena_find_user():
    """Check if arena.find_user_by_id() and arena.find_user_by_username() work"""
    arena = Arena()
    user1 = arena.register_user("Jordi")
    user2 = arena.register_user("Jordi")
    user3 = arena.register_user("Petit")
    
    assert user2.id() in arena.users() and user3.id() in arena.users(), "Error: User2 and User3 not registered correctly "

    found_user = arena.find_user_by_id(user1.id())
    assert found_user == user1, "Error: User not found by ID"
    
    non_existent = arena.find_user_by_id(uuid.uuid4())
    assert non_existent is None, "Error: Non_existent user ID not handled correctly"

    jordis = arena.find_user_by_username("Jordi")
    assert len(jordis) == 2, "Error: Incorrect number of users found by name"

    no_names = arena.find_user_by_username("Cortadella")
    assert len(no_names) == 0, "Error: Non-existent name search failed"

def test_arena_user_games():
    """Check if arena.user_games() works"""
    arena = Arena()
    user1 = arena.register_user("USERNAME")
    user2 = arena.register_user("USERNAME")
    arena.login(user1)
    arena.login(user2)

    no_games = arena.user_games(uuid.uuid4())
    assert no_games == [], "Error: Games returned for non-existent user"
    game1 = arena.create_game(user1.id(), user2.id())
    game2 = arena.create_game(user1.id(), user2.id())

    assert game1 is not None, "Error:Game1 should be Game"
    assert game1.id() in arena.games() and game2 is None, "Error:Game1 not created correctly and game2 should be None"

    user1_games = arena.user_games(user1.id())
    assert len(user1_games) == 1, "Error: Incorrect number of games retrieved"

def test_current_player():
    """Check if game.current_player() works"""
    arena = Arena()
    user1 = arena.register_user("Player1")
    user2 = arena.register_user("Player2")
    arena.login(user1)
    arena.login(user2)
    game = arena.create_game(user1.id(), user2.id())

    game = Game(user1,user2,Board(Dice(4,5),turn = 2))
    assert game.current_player() == user2, "Error: When board is BLACK, should return user2"

    game = Game(user1,user2,Board(Dice(4,5),cells=[-6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]))
    assert game.current_player() == None, "Error: When game is over, should return None"

def test_apply_move():
    """Check if arena.apply_move works"""
    arena = Arena()
    user1 = arena.register_user("Player1")
    user2 = arena.register_user("Player2")
    arena.login(user1)
    arena.login(user2)
    game = arena.create_game(user1.id(), user2.id())
    assert game is not None
    game._board = Board(Dice(4,6))
    arena.apply_move(game.id(),user1.id(),Move([Jump(0,6),Jump(0,4)]))
    assert game.board().turn() == 2, "Error: The turn should be 2"

    game._board = Board(Dice(5,6), turn= 1, cells= [-6,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2])
    arena.apply_move(game.id(),user1.id(),Move([Jump(23,6),Jump(23,5)]))
    assert game.current_player() is None, "Error: The current player should be None"

def test_arena_information():
    """Check if arena.information() works"""
    arena = Arena()
    user = arena.register_user("TestUser")
    user.win_game()
    user.lose_game()
    
    info = arena.information(user)
    assert "id:" in info, "Error: User information not formatted correctly"
    
    arena = Arena()
    unreg_info = arena.information(user)
    assert unreg_info == "unregistered user", "Unregistered user handling failed"

def test_arena_save_and_load1():
    """Check if the save and load methods work 1"""
    arena = Arena()
    user1 = arena.register_user("User1")
    user2 = arena.register_user("User2")
    arena.login(user1)
    arena.login(user2)

    game = arena.create_game(user1.id(), user2.id())
    assert game is not None, "Error:Game should be Game"
    assert game.id() in arena.games(), "Error:Game not created correctly"


    filename = "test_arena.pkl"
    assert arena.save_to_file(filename), "Error: Failed to save Arena"

    loaded_arena = Arena.load_from_file(filename)
    assert loaded_arena is not None, "Error: Failed to load Arena"
    assert len(loaded_arena.games()) == len(arena.games()), "Error: Games not preserved during save and/or load"
    assert len(loaded_arena.users()) == len(arena.users()), "Error: Users not preserved during save and/or load"

def test_arena_save_and_load2():
    """Check if the save and load methods work 2"""
    arena = Arena()
    user1 = arena.register_user("JORDI")
    user2 = arena.register_user("PETIT")
    arena.login(user1)
    arena.login(user2)
    game = arena.create_game(user1.id(), user2.id())

    assert game is not None, "Error: Game should be Game"

    filename = "test_arena.pkl"
    save_result = arena.save_to_file(filename)
    assert save_result, "Error: Arena save failed"
    
    loaded_arena = Arena.load_from_file(filename)
    assert loaded_arena is not None, "Error: Arena load failed"
    
    non_existent = Arena.load_from_file("non_existent.pkl")
    assert non_existent is None, "Error: non_existent file load not handled"


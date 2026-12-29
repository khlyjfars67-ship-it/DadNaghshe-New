from game.engine import GameEngine

def test_game_status():
    game = GameEngine()
    status = game.get_status()
    assert status["players"] == 0
    assert status["countries"] == 0

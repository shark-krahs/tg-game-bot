"""
Game system initialization.
"""
from .base import GameFactory, GameConfig, GameState, GameMove
from .pentago import PentagoGame
from .tetris import TetrisGame
from .fifteen import FifteenGame

# Register available games
GameFactory.register_game('pentago', PentagoGame)
GameFactory.register_game('tetris', TetrisGame)
GameFactory.register_game('fifteen', FifteenGame)

__all__ = ['GameFactory', 'GameConfig', 'GameState', 'GameMove']

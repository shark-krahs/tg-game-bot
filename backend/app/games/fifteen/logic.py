"""
Fifteen puzzle game logic implementation.
"""

import copy
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from backend.app.games.base import AbstractGameLogic, GameConfig, GameMove, GameState, TimeControl
from backend.app.games.fifteen.board import FifteenBoard


class FifteenGame(AbstractGameLogic):
    """Fifteen puzzle for two players."""

    def __init__(self):
        self.board = FifteenBoard()
        self.config = GameConfig(
            game_type="fifteen",
            name="Fifteen Puzzle",
            description="Solve the same 15-puzzle faster than your opponent.",
            min_players=2,
            max_players=2,
            default_time_control=TimeControl(type="untimed", initial_time=0, increment=0),
            board_config={"size": self.board.BOARD_SIZE},
        )

    def get_config(self) -> GameConfig:
        return self.config

    def initialize_game(
        self, game_id: str, players: List[Dict[str, Any]], time_control: TimeControl
    ) -> GameState:
        game_players = []
        for i, player in enumerate(players):
            game_players.append(
                {
                    "id": player.get("id", i),
                    "name": player.get("name", f"Player {i + 1}"),
                    "color": player.get("color", f"color_{i}"),
                    "user_id": player.get("user_id"),
                }
            )

        return GameState(
            game_id=game_id,
            game_type="fifteen",
            status="waiting",
            players=game_players,
            current_player=0,
            board_state=self.board.initialize_board(),
            time_remaining={i: 0.0 for i in range(len(players))},
            winner=None,
            moves_history=[],
            chat_history=[],
            created_at=datetime.now(),
            config=self.config,
            time_control=time_control,
        )

    def process_move(
        self, game_state: GameState, move: Dict[str, Any], player_id: int
    ) -> Tuple[GameState, bool]:
        new_state = GameState(
            game_id=game_state.game_id,
            game_type=game_state.game_type,
            status=game_state.status,
            players=game_state.players.copy(),
            current_player=game_state.current_player,
            board_state=copy.deepcopy(game_state.board_state),
            time_remaining=game_state.time_remaining.copy(),
            winner=game_state.winner,
            moves_history=game_state.moves_history.copy(),
            chat_history=game_state.chat_history.copy(),
            created_at=game_state.created_at,
            config=game_state.config,
            time_control=game_state.time_control,
            time_control_str=getattr(game_state, "time_control_str", None),
            disconnect_timer=game_state.disconnect_timer,
            disconnected_player=game_state.disconnected_player,
        )

        if new_state.status != "playing":
            return new_state, False

        if not self.board.is_valid_move(new_state.board_state, move, player_id):
            return new_state, False

        new_state.board_state = self.board.apply_move(
            new_state.board_state, move, player_id
        )

        if not getattr(new_state, "started_at", None):
            new_state.started_at = datetime.now()

        game_move = GameMove(
            player_id=player_id, move_data=move, timestamp=datetime.now()
        )
        game_move.board_state_after = new_state.board_state
        game_move.time_remaining_after = new_state.time_remaining.copy()
        new_state.moves_history.append(game_move)

        if self.board.is_solved(
            new_state.board_state["boards"][player_id],
            new_state.board_state["goal"],
        ):
            started_at = getattr(new_state, "started_at", None)
            elapsed = (
                (datetime.now() - started_at).total_seconds()
                if started_at
                else 0.0
            )
            solve_times = new_state.board_state.get("solve_times", [None, None])
            solve_times[player_id] = elapsed
            new_state.board_state["solve_times"] = solve_times
            new_state.winner = new_state.players[player_id]["name"]
            new_state.status = "finished"

        return new_state, True

    def get_valid_moves(
        self, game_state: GameState, player_id: int
    ) -> List[Dict[str, Any]]:
        moves = []
        board = game_state.board_state["boards"][player_id]
        for y in range(self.board.BOARD_SIZE):
            for x in range(self.board.BOARD_SIZE):
                move = {"x": x, "y": y}
                if self.board.is_valid_move(game_state.board_state, move, player_id):
                    moves.append(move)
        return moves

    def check_game_end(self, game_state: GameState) -> Optional[int]:
        if game_state.status == "finished":
            return game_state.winner
        return None

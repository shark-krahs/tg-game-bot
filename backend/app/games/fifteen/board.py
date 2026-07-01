"""
Fifteen puzzle board logic.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from backend.app.games.base import AbstractGameBoard


class FifteenBoard(AbstractGameBoard):
    """15-puzzle board utilities."""

    BOARD_SIZE = 4

    def initialize_board(self) -> Dict[str, Any]:
        goal = self._goal_board()
        start = self._generate_solvable_board(goal)
        return {
            "size": self.BOARD_SIZE,
            "goal": goal,
            "boards": [self._copy_board(start), self._copy_board(start)],
            "solve_times": [None, None],
        }

    def is_valid_move(
        self, board_state: Dict[str, Any], move: Dict[str, Any], player_id: int
    ) -> bool:
        if not isinstance(move, dict):
            return False
        x = move.get("x")
        y = move.get("y")
        if not self._in_bounds(x, y):
            return False

        board = board_state.get("boards", [])[player_id]
        if board[y][x] is None:
            return False

        empty_pos = self._find_empty(board)
        if empty_pos is None:
            return False

        ex, ey = empty_pos
        return abs(ex - x) + abs(ey - y) == 1

    def apply_move(
        self, board_state: Dict[str, Any], move: Dict[str, Any], player_id: int
    ) -> Dict[str, Any]:
        x = move["x"]
        y = move["y"]
        new_state = self._copy_board_state(board_state)
        board = new_state["boards"][player_id]

        ex, ey = self._find_empty(board)
        board[ey][ex], board[y][x] = board[y][x], board[ey][ex]
        return new_state

    def check_winner(self, board_state: Dict[str, Any]) -> Optional[int]:
        boards = board_state.get("boards", [])
        goal = board_state.get("goal")
        for index, board in enumerate(boards):
            if self.is_solved(board, goal):
                return index
        return None

    def is_draw(self, board_state: Dict[str, Any]) -> bool:
        return False

    def is_solved(self, board: List[List[Optional[int]]], goal: List[List[Optional[int]]]) -> bool:
        return board == goal

    def calculate_progress(self, board_state: Dict[str, Any]) -> List[int]:
        goal = board_state.get("goal")
        boards = board_state.get("boards", [])
        total = self.BOARD_SIZE * self.BOARD_SIZE - 1
        progress = []
        for board in boards:
            correct = self._count_correct_tiles(board, goal)
            progress.append(int((correct / total) * 100))
        return progress

    def _count_correct_tiles(
        self, board: List[List[Optional[int]]], goal: List[List[Optional[int]]]
    ) -> int:
        correct = 0
        for y in range(self.BOARD_SIZE):
            for x in range(self.BOARD_SIZE):
                if goal[y][x] is None:
                    continue
                if board[y][x] == goal[y][x]:
                    correct += 1
        return correct

    def _goal_board(self) -> List[List[Optional[int]]]:
        values = list(range(1, self.BOARD_SIZE * self.BOARD_SIZE)) + [None]
        return [
            values[i : i + self.BOARD_SIZE]
            for i in range(0, len(values), self.BOARD_SIZE)
        ]

    def _generate_solvable_board(
        self, goal: List[List[Optional[int]]]
    ) -> List[List[Optional[int]]]:
        values = list(range(1, self.BOARD_SIZE * self.BOARD_SIZE)) + [None]
        while True:
            random.shuffle(values)
            board = [
                values[i : i + self.BOARD_SIZE]
                for i in range(0, len(values), self.BOARD_SIZE)
            ]
            if board != goal and self._is_solvable(board):
                return board

    def _is_solvable(self, board: List[List[Optional[int]]]) -> bool:
        flat = [tile for row in board for tile in row if tile is not None]
        inversions = 0
        for i in range(len(flat)):
            for j in range(i + 1, len(flat)):
                if flat[i] > flat[j]:
                    inversions += 1

        empty_pos = self._find_empty(board)
        if empty_pos is None:
            return False
        _, empty_row = empty_pos
        blank_row_from_bottom = self.BOARD_SIZE - empty_row

        if self.BOARD_SIZE % 2 == 1:
            return inversions % 2 == 0

        if blank_row_from_bottom % 2 == 0:
            return inversions % 2 == 1
        return inversions % 2 == 0

    def _find_empty(
        self, board: List[List[Optional[int]]]
    ) -> Optional[Tuple[int, int]]:
        for y in range(self.BOARD_SIZE):
            for x in range(self.BOARD_SIZE):
                if board[y][x] is None:
                    return x, y
        return None

    def _in_bounds(self, x: Any, y: Any) -> bool:
        if not isinstance(x, int) or not isinstance(y, int):
            return False
        return 0 <= x < self.BOARD_SIZE and 0 <= y < self.BOARD_SIZE

    def _copy_board(
        self, board: List[List[Optional[int]]]
    ) -> List[List[Optional[int]]]:
        return [row[:] for row in board]

    def _copy_board_state(self, board_state: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "size": board_state.get("size", self.BOARD_SIZE),
            "goal": self._copy_board(board_state.get("goal", self._goal_board())),
            "boards": [
                self._copy_board(board_state["boards"][0]),
                self._copy_board(board_state["boards"][1]),
            ],
            "solve_times": list(board_state.get("solve_times", [None, None])),
        }

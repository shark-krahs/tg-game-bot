import { GameEngine, GameState, Move, MoveFormProps } from "../../types";
import FifteenBoard from "./FifteenBoard";
import { BOARD_SIZE } from "./constants";

export class FifteenEngine implements GameEngine {
  id = "fifteen";
  name = "Fifteen Puzzle";
  boardComponent = FifteenBoard;
  moveFormComponent = undefined;

  getInitialBoard(): number[][] {
    return Array(BOARD_SIZE)
      .fill(null)
      .map(() => Array(BOARD_SIZE).fill(null));
  }

  moveValidator(move: Move, state: GameState): boolean {
    if (move.type !== "fifteen_move") return false;

    const { x, y } = move.data;
    if (x < 0 || x >= BOARD_SIZE || y < 0 || y >= BOARD_SIZE) return false;

    const board = state.board;
    if (!board?.[y] || board[y][x] === null) return false;

    const empty = this.findEmpty(board);
    if (!empty) return false;

    return Math.abs(empty.x - x) + Math.abs(empty.y - y) === 1;
  }

  getValidMoves(state: GameState): Move[] {
    const moves: Move[] = [];
    const board = state.board;
    if (!board) return moves;

    for (let y = 0; y < BOARD_SIZE; y++) {
      for (let x = 0; x < BOARD_SIZE; x++) {
        const move: Move = { type: "fifteen_move", data: { x, y } };
        if (this.moveValidator(move, state)) {
          moves.push(move);
        }
      }
    }

    return moves;
  }

  createMove(gameState: GameState, selectedData: any): Move | null {
    const { selectedCell } = selectedData;
    if (!selectedCell) return null;

    return {
      type: "fifteen_move",
      data: {
        x: selectedCell.x,
        y: selectedCell.y,
      },
    };
  }

  getMoveFormProps(
    _gameState: GameState,
    selectedData: any,
    handlers: any,
  ): MoveFormProps {
    return {
      selectedCell: selectedData.selectedCell,
      selectedQuadrant: null,
      selectedDirection: null,
      handleQuadrantSelect: handlers.onQuadrantSelect || (() => {}),
      handleDirectionSelect: handlers.onDirectionSelect || (() => {}),
      sendMove: handlers.onMoveSubmit || (() => {}),
      cancelMove: handlers.onMoveCancel || (() => {}),
      getQuadrantName: () => "unknown",
    };
  }

  private findEmpty(board: (number | null)[][]): { x: number; y: number } | null {
    for (let y = 0; y < board.length; y++) {
      for (let x = 0; x < board[y]!.length; x++) {
        if (board[y]![x] === null) {
          return { x, y };
        }
      }
    }
    return null;
  }
}

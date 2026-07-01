import React from "react";
import { useTranslation } from "react-i18next";
import { GameBoardProps } from "../../types";
import { BOARD_SIZE } from "./constants";

const FifteenBoard: React.FC<GameBoardProps> = ({
  gameState,
  onMoveSubmit,
  readOnly = false,
  viewerName,
}) => {
  const { t } = useTranslation("gameClient");

  if (gameState.game_type !== "fifteen") {
    return (
      <div>
        {t("gameNotSupported")}: {gameState.game_type || ""}
      </div>
    );
  }

  const board = gameState.board || [];
  const size = gameState.board_state?.size || BOARD_SIZE;
  const progress = gameState.board_state?.progress || [];
  const elapsed = gameState.board_state?.elapsed || [];
  const solveTimes = gameState.board_state?.solve_times || [];

  const myIndex = (() => {
    if (!viewerName) return 0;
    const idx = gameState.players.findIndex((p) => p.name === viewerName);
    return idx >= 0 ? idx : 0;
  })();
  const opponentIndex = myIndex === 0 ? 1 : 0;

  const emptyPos = findEmpty(board);

  const handleTileClick = (x: number, y: number) => {
    if (readOnly || gameState.status !== "playing") return;
    if (!board[y] || board[y]![x] === null) return;
    if (!emptyPos) return;
    if (Math.abs(emptyPos.x - x) + Math.abs(emptyPos.y - y) !== 1) return;

    onMoveSubmit?.({ type: "fifteen_move", data: { x, y } });
  };

  const formatTime = (seconds: number) => {
    const minutes = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${minutes.toString().padStart(2, "0")}:${secs
      .toString()
      .padStart(2, "0")}`;
  };

  const mySolvedTime = solveTimes[myIndex];
  const opponentSolvedTime = solveTimes[opponentIndex];

  return (
    <div className="fifteen-board">
      <div className="fifteen-board__meta">
        <div>
          {t("yourProgress")}: {progress[myIndex] ?? 0}%
        </div>
        <div>
          {t("opponentProgress")}: {progress[opponentIndex] ?? 0}%
        </div>
        {gameState.status === "playing" && elapsed[myIndex] !== undefined && (
          <div>
            {t("elapsedTime")}: {formatTime(elapsed[myIndex])}
          </div>
        )}
        {mySolvedTime !== undefined && mySolvedTime !== null && (
          <div>
            {t("yourSolveTime")}: {formatTime(mySolvedTime)}
          </div>
        )}
        {opponentSolvedTime !== undefined && opponentSolvedTime !== null && (
          <div>
            {t("opponentSolveTime")}: {formatTime(opponentSolvedTime)}
          </div>
        )}
      </div>

      <div
        className="fifteen-board__grid"
        style={{
          gridTemplateColumns: `repeat(${size}, var(--fifteen-cell-size))`,
        }}
      >
        {board.map((row, y) =>
          row.map((value, x) => {
            const isEmpty = value === null;
            const isMovable =
              !isEmpty &&
              emptyPos &&
              Math.abs(emptyPos.x - x) + Math.abs(emptyPos.y - y) === 1;
            return (
              <button
                key={`${x}-${y}`}
                className={`fifteen-tile${isEmpty ? " fifteen-tile--empty" : ""}${
                  isMovable ? " fifteen-tile--movable" : ""
                }`}
                onClick={() => handleTileClick(x, y)}
                disabled={readOnly || gameState.status !== "playing" || !isMovable}
                type="button"
              >
                {isEmpty ? "" : value}
              </button>
            );
          }),
        )}
      </div>
    </div>
  );
};

const findEmpty = (
  board: (number | null)[][],
): { x: number; y: number } | null => {
  for (let y = 0; y < board.length; y++) {
    for (let x = 0; x < board[y]!.length; x++) {
      if (board[y]![x] === null) {
        return { x, y };
      }
    }
  }
  return null;
};

export default FifteenBoard;

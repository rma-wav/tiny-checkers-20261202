# tiny-checkers-20261202

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/rma-wav/tiny-checkers-20261202/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/rma-wav/tiny-checkers-20261202/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers engine in 4,096 bytes of Python, entered in the make.fun
competition [tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201)
("The strongest checkers engine in 4 KB of Python, 1 December 2026").

`main.py` plays every game through the env and picks its move with a real
search: negamax alpha-beta with a transposition table, capture-only
quiescence, and iterative deepening to a fixed node budget (22,000 nodes
a move), never a clock, so the same position always gets the same move.
Evaluation is material (man 100, king 200) with piece-square terms for
advancement, back-rank guard, and king centralisation. It is written from
scratch for this competition.

## The lifecycle

1. `POST /game {}` serves the game in play (the first call starts it).
2. While its `status` is `your_move`, send one of its `legal_moves` with
   `POST /move {"game": n, "move": "c3d4"}`; the house answers with its
   own move in the same answer.
3. Once the game is `over`, `POST /game {}` again starts the next one.
4. When `/game` answers `{"status": "done"}`, the trial is over: exit.

A position is 32 letters, one per dark square (a1 c1 e1 g1 b2 d2 ...
h8), then the side to move and the plies since the last capture. A
move is the squares its piece stands on in turn: `c3d4`, `a3c5e7`.

## The size rule

- `main.py` is the whole engine: at most 4,096 bytes as committed,
  Python 3.13, standard library only. It reads, imports or execs no other
  file in the repository.
- The rest of the tree (this README, LICENSE) is at most 8,192 bytes in
  all, and no file over 4,096. MIT licence, see LICENSE.

## The clock

The env gives the engine 15 seconds of thinking a game, 360 for a
trial of up to 24 games, kept on its side from serving a position to the
move reaching it, and at most 10 seconds a move. The search is sized by
nodes, never by `clock_left_ms`, so trials replay move for move.

## License

MIT. See [LICENSE](LICENSE).

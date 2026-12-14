# Chess

A chess game in Python, played in the terminal by two people on one computer.

## Roadmap

- [x] Make the whole game functional.
- [ ] Make an algorithm for automatic playing.
- [ ] Make a desktop application or website application for visual.
- [ ] Create an AI model to play with.
- [ ] Integrate personality into that chess AI.

## How to play

    python main.py

The main menu has these options:

1. **Play as White:** White is at the bottom of the board.
2. **Play as Black:** the board is flipped so Black is at the bottom.
3. **How to play:** shows the controls.
4. **Quit:** closes the program.

Both players still type the moves on the same computer, and White always moves first. When a game ends, press Enter to return to the main menu.

During a game, type the start square, then the end square.

| Action | What to type |
|---|---|
| Move a piece | `e2e4` |
| Castle (move the king two squares) | `e1g1` or `e1c1` (Black: `e8g8` or `e8c8`) |
| Promote a pawn | `e7e8q`, `e7e8r`, `e7e8b` or `e7e8n` (a queen if you leave off the letter) |
| Leave the game and return to the menu (the game is not saved) | `menu` |

## Reading the board

The first letter is the piece and the second is its color (`w` white, `b` black). A `.` is an empty square.

| Letter | Piece |
|---|---|
| `p` | pawn |
| `r` | rook |
| `n` | knight |
| `b` | bishop |
| `q` | queen |
| `k` | king |

For example, `nw` is a white knight and `qb` is a black queen.

## Rules included

- All normal piece moves, check and checkmate
- Castling, en passant and pawn promotion
- Draws by stalemate, fifty-move rule, threefold repetition and not enough material (the game applies these automatically)

## How it works

### The board

- The board is an 8x8 list holding only the pieces and empty squares. The rank and file labels are added when it is printed.
- Flipping only changes the order the squares are printed in. The board and square names stay the same, so `e2e4` means the same move from either side.
- Inside the code, uppercase is White and lowercase is Black. The `w` and `b` tags are only for display.

### Square names

- Players use a letter and a number, such as `a1` or `f4`: (x, y) = (a, 1).
- The code uses (row, column), where row 0 is rank 8. So `a1` is `(7, 0)`.
- `parse_square()` and `square_name()` convert between the two.

### Pieces

- The board is the only place pieces are stored.
- When a dictionary is needed, `pieces()` builds one with each position as the key and its color and piece as the value: `{"e1": ("white", "k")}`.

## Files

| File | Job |
|---|---|
| `board.py` | Rules and game state. It never prints or asks for input. |
| `main.py` | Main menu, board display, move input and turns. |
| `test_chess.py` | Checks the rules. |
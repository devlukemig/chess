from board import GameState, Move, FILES, parse_square, color_of


HELP = """
Move:     type the start and end square, like e2e4
Castle:   move the king two squares, like e1g1
Promote:  add q, r, b or n, like e7e8n
Pieces:   first letter is the piece, second is the color (w or b)
          p pawn, r rook, n knight, b bishop, q queen, k king
In game:  type menu to go back to the main menu"""


def piece_label(piece):
    """'P' -> 'pw' (white pawn), 'p' -> 'pb' (black pawn), '.' stays empty."""
    if piece == ".":
        return ". "
    return piece.lower() + color_of(piece)[0]


def board_view(state, bottom):
    """Draw the board with the chosen color's side at the bottom."""
    flipped = bottom == "black"
    order = range(7, -1, -1) if flipped else range(8)
    print()
    for r in order:
        print(8 - r, " ", " ".join(piece_label(state.board[r][c]) for c in order))
    print("\n   ", "  ".join(FILES[c] for c in order))


def ask_move(state):
    """Keep asking until the player types a legal move. None means go to the menu."""
    legal = state.legal_moves()
    while True:
        text = input("Your move (e2e4, or menu): ").strip().lower()
        if text == "menu":
            return None
        try:
            if len(text) not in (4, 5):
                raise ValueError
            start, end = parse_square(text[:2]), parse_square(text[2:4])
        except ValueError:
            print("Type the start and end square, like e2e4 (e7e8q to promote).")
            continue
        promotion = text[4:] or None
        # A pawn reaching the last rank becomes a queen unless you say otherwise.
        for choice in (Move(start, end, promotion), Move(start, end, promotion or "q")):
            if choice in legal:
                return choice
        print("That move is not legal.")


def play_game(bottom):
    """Run one game from the start position, then return to the menu."""
    state = GameState()
    while True:
        board_view(state, bottom)
        result = state.result()
        if result:
            print(result)
            input("Press Enter to return to the main menu.")
            return
        check = " (check!)" if state.in_check(state.turn) else ""
        print(f"{state.turn.title()} to move{check}")
        move = ask_move(state)
        if move is None:
            return
        state = state.make_move(move)


def main():
    while True:
        print("\n=== CHESS ===")
        print("1. Play as White")
        print("2. Play as Black")
        print("3. How to play")
        print("4. Quit")
        choice = input("Choose 1-4: ").strip()
        if choice == "1":
            play_game("white")
        elif choice == "2":
            play_game("black")
        elif choice == "3":
            print(HELP)
            input("Press Enter to return to the main menu.")
        elif choice == "4":
            print("Goodbye!")
            return
        else:
            print("Please type 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()
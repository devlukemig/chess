from collections import namedtuple

FILES = "abcdefgh"
Move = namedtuple("Move", "start end promotion", defaults=[None])

START = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

KNIGHT = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
ROOK = [(-1, 0), (1, 0), (0, -1), (0, 1)]
BISHOP = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
KING = ROOK + BISHOP
SLIDERS = {"r": ROOK, "b": BISHOP, "q": KING}

# Moving from (or capturing on) these squares removes these castling rights.
RIGHTS_LOST = {(7, 4): "KQ", (7, 0): "Q", (7, 7): "K",
               (0, 4): "kq", (0, 0): "q", (0, 7): "k"}


def parse_square(text):
    """'a1' -> (7, 0). Row 0 is rank 8."""
    if len(text) != 2 or text[0] not in FILES or text[1] not in "12345678":
        raise ValueError(f"Not a square: {text}")
    return 8 - int(text[1]), FILES.index(text[0])


def square_name(square):
    row, col = square
    return f"{FILES[col]}{8 - row}"


def color_of(piece):
    if piece == ".":
        return None
    return "white" if piece.isupper() else "black"


def other(color):
    return "black" if color == "white" else "white"


def on_board(row, col):
    return 0 <= row < 8 and 0 <= col < 8


class GameState:
    def __init__(self, fen=START):
        """Load a position from FEN, the standard one-line chess notation."""
        parts = fen.split()
        self.board = []
        for rank in parts[0].split("/"):
            row = []
            for ch in rank:
                row += ["."] * int(ch) if ch.isdigit() else [ch]
            self.board.append(row)
        self.turn = "white" if parts[1] == "w" else "black"
        self.castling = "" if parts[2] == "-" else parts[2]
        self.en_passant = None if parts[3] == "-" else parse_square(parts[3])
        self.halfmove = int(parts[4]) if len(parts) > 4 else 0
        self.history = [self.key()]

    def key(self):
        squares = "".join("".join(row) for row in self.board)
        ep = self.en_passant
        # En passant only makes a position different if a pawn can use it.
        if ep:
            row = ep[0] + (1 if self.turn == "white" else -1)
            pawn = "P" if self.turn == "white" else "p"
            if not any(on_board(row, ep[1] + d) and self.board[row][ep[1] + d] == pawn
                       for d in (-1, 1)):
                ep = None
        return squares, self.turn, self.castling, ep

    def pieces(self):
        """{'e1': ('white', 'k'), ...}, built from the board when needed."""
        return {square_name((r, c)): (color_of(p), p.lower())
                for r, row in enumerate(self.board)
                for c, p in enumerate(row) if p != "."}

    # ---------- attacks ----------
    def is_attacked(self, square, by):
        r, c = square
        def has(row, col, kinds):
            if not on_board(row, col):
                return False
            p = self.board[row][col]
            return color_of(p) == by and p.lower() in kinds

        pawn_row = r + (1 if by == "white" else -1)
        if has(pawn_row, c - 1, "p") or has(pawn_row, c + 1, "p"):
            return True
        if any(has(r + dr, c + dc, "n") for dr, dc in KNIGHT):
            return True
        if any(has(r + dr, c + dc, "k") for dr, dc in KING):
            return True
        for directions, kinds in ((ROOK, "rq"), (BISHOP, "bq")):
            for dr, dc in directions:
                row, col = r + dr, c + dc
                while on_board(row, col):
                    if self.board[row][col] != ".":
                        if has(row, col, kinds):
                            return True
                        break
                    row, col = row + dr, col + dc
        return False

    def in_check(self, color):
        king = "K" if color == "white" else "k"
        for r in range(8):
            for c in range(8):
                if self.board[r][c] == king:
                    return self.is_attacked((r, c), other(color))
        return False

    # ---------- move generation ----------
    def _pseudo_moves(self):
        """Moves that follow piece patterns but may leave the king in check."""
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if color_of(piece) != self.turn:
                    continue
                kind = piece.lower()
                if kind == "p":
                    yield from self._pawn_moves(r, c)
                elif kind in SLIDERS:
                    for dr, dc in SLIDERS[kind]:
                        row, col = r + dr, c + dc
                        while on_board(row, col):
                            target = self.board[row][col]
                            if color_of(target) == self.turn:
                                break
                            yield Move((r, c), (row, col))
                            if target != ".":
                                break
                            row, col = row + dr, col + dc
                else:
                    for dr, dc in KNIGHT if kind == "n" else KING:
                        row, col = r + dr, c + dc
                        if on_board(row, col) and color_of(self.board[row][col]) != self.turn:
                            yield Move((r, c), (row, col))
                    if kind == "k":
                        yield from self._castle_moves(r, c)

    def _pawn_moves(self, r, c):
        step, home = (-1, 6) if self.turn == "white" else (1, 1)
        targets = []
        if on_board(r + step, c) and self.board[r + step][c] == ".":
            targets.append((r + step, c))
            if r == home and self.board[r + 2 * step][c] == ".":
                targets.append((r + 2 * step, c))
        for col in (c - 1, c + 1):
            if on_board(r + step, col) and (
                    color_of(self.board[r + step][col]) == other(self.turn)
                    or (r + step, col) == self.en_passant):
                targets.append((r + step, col))
        for end in targets:
            if end[0] in (0, 7):
                for promotion in "qrbn":
                    yield Move((r, c), end, promotion)
            else:
                yield Move((r, c), end)

    def _castle_moves(self, r, c):
        home = 7 if self.turn == "white" else 0
        enemy = other(self.turn)
        if (r, c) != (home, 4) or self.is_attacked((r, c), enemy):
            return
        rook = "R" if self.turn == "white" else "r"
        # (right, rook column, squares that must be empty, squares king crosses)
        options = (("K", 7, (5, 6), (5, 6)), ("Q", 0, (1, 2, 3), (3, 2)))
        for right, rook_col, empty, path in options:
            if self.turn == "black":
                right = right.lower()
            if (right in self.castling and self.board[home][rook_col] == rook
                    and all(self.board[home][x] == "." for x in empty)
                    and not any(self.is_attacked((home, x), enemy) for x in path)):
                yield Move((r, c), (home, path[1]))

    def legal_moves(self):
        return [m for m in self._pseudo_moves()
                if not self.make_move(m).in_check(self.turn)]

    def make_move(self, move):
        """Return a NEW state. The current one is never changed."""
        new = GameState.__new__(GameState)
        new.board = [row[:] for row in self.board]
        (r, c), (row, col) = move.start, move.end
        piece = new.board[r][c]
        kind = piece.lower()
        capture = new.board[row][col] != "."

        new.board[r][c] = "."
        if kind == "p" and move.end == self.en_passant:
            new.board[r][col] = "."
            capture = True
        if move.promotion:
            piece = move.promotion.upper() if self.turn == "white" else move.promotion
        new.board[row][col] = piece
        if kind == "k" and abs(col - c) == 2:
            rook_from, rook_to = (7, 5) if col == 6 else (0, 3)
            new.board[r][rook_to] = new.board[r][rook_from]
            new.board[r][rook_from] = "."

        lost = RIGHTS_LOST.get(move.start, "") + RIGHTS_LOST.get(move.end, "")
        new.castling = "".join(x for x in self.castling if x not in lost)
        new.en_passant = ((r + row) // 2, c) if kind == "p" and abs(row - r) == 2 else None
        new.halfmove = 0 if kind == "p" or capture else self.halfmove + 1
        new.turn = other(self.turn)
        new.history = self.history + [new.key()]
        return new

    # ---------- game end ----------
    def insufficient_material(self):
        extra = [(p.lower(), (r + c) % 2) for r, row in enumerate(self.board)
                 for c, p in enumerate(row) if p not in ".Kk"]
        if len(extra) <= 1:
            return not extra or extra[0][0] in "bn"
        # Any number of bishops, all on the same square color.
        return all(k == "b" for k, _ in extra) and len({s for _, s in extra}) == 1

    def result(self):
        """None while the game is running, otherwise a message."""
        if not self.legal_moves():
            if self.in_check(self.turn):
                return f"Checkmate. {other(self.turn).title()} wins."
            return "Draw by stalemate."
        if self.halfmove >= 100:
            return "Draw by the fifty-move rule."
        if self.history.count(self.history[-1]) >= 3:
            return "Draw by repetition."
        if self.insufficient_material():
            return "Draw: not enough material to checkmate."
        return None
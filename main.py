board = [
    ["8", "r", "n", "b", "q", "k", "b", "n", "r"],
    ["7", "p", "p", "p", "p", "p", "p", "p", "p"],
    ["6", ".", ".", ".", ".", ".", ".", ".", "."],
    ["5", ".", ".", ".", ".", ".", ".", ".", "."],
    ["4", ".", ".", ".", ".", ".", ".", ".", "."],
    ["3", ".", ".", ".", ".", ".", ".", ".", "."],
    ["2", "p", "p", "p", "p", "p", "p", "p", "p"],
    ["1", "r", "n", "b", "q", "k", "b", "n", "r"],
    [" ", "a", "b", "c", "d", "e", "f", "g", "h"]  
]

boardXaxis = ["a", "b", "c", "d", "e", "f", "g", "h"]
boardYaxis = [1, 2, 3, 4, 5, 6, 7, 8]



pieces = {"pawn": {"color": None, "position": None}, "rook": {"color": None, "position": None}, "knight": {"color": None, "position": None}, "bishop": {"color": None, "position": None}, "queen": {"color": None, "position": None}, "king": {"color": None, "position": None}}

def boardView():
    for i in range(len(board)):
        print(" ".join(board[i]))


def movePiece(piece, startPos, endPos):
    print()
    
boardView()
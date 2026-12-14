# chess

- Make the whole game functional.
- Make a algorithm for automatic playing.
- Create an ai model to play with.
- Integrate personality into that chess ai.

# HOW IT WORKS
## First Plan
- Every 0 of an index in a board will be the y axis of the board.
- Every letter on the last index will be the x axis of the board.
## Second Plan
- Use x and y axis to identify board placement such as a1, a2, f4, f5.
- It will look like this (x, y) = (a, 1).
- The pieces will be contained in a dictionary variable having a key value of color and position.
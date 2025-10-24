# Chess Capture Checker
# This program lets the user place a white chess piece (pawn or rook)
# and several black pieces, then checks which black pieces the white one can capture.

# These are constants (fixed values) that represent the chessboard layout.
COLUMNS, ROWS = 'abcdefgh', '12345678'  # Chessboard columns and rows
VALID_PIECES = ['pawn', 'rook']         # Only two piece types are supported for simplicity
PIECE_LIMITS = {'pawn': 8, 'rook': 2}   # Standard chess limits per color


# Function: Check if a position is valid (like 'a1' or 'h8')
def is_valid_position(pos):
    # Returns True if the input is exactly 2 characters,
    # the first character is a valid column (a–h),
    # and the second is a valid row (1–8)
    return len(pos) == 2 and pos[0] in COLUMNS and pos[1] in ROWS


# Function: Convert chess notation (like 'a1') into numeric coordinates (like (0,0))
def parse_position(pos):
    # Convert the letter (column) into a number using its index in 'abcdefgh'
    col = COLUMNS.index(pos[0])
    # Convert the row (1–8) into a 0–7 index by subtracting 1
    row = int(pos[1]) - 1
    # Return both as a tuple (x, y)
    return (col, row)


# Function: Convert numeric coordinates back to chess notation (e.g., (0,0) → 'a1')
def pos_to_notation(pos):
    # Convert the column number back to a letter, and row index back to 1–8
    return f"{COLUMNS[pos[0]]}{pos[1] + 1}"


# Helper Function: Ask the user for a piece and position
def get_piece_input(prompt, current_pieces=None, allow_done=False):
    """
    This function gets user input like 'pawn a2'.
    If allow_done=True, user can also type 'done' to stop adding pieces.
    current_pieces is a dict to enforce piece limits
    """
    if current_pieces is None:
        current_pieces = {}

    while True:  # Keep asking until we get a valid input
        inp = input(prompt).lower().strip()  # Read user input, make lowercase, remove spaces

        # If user typed 'done' and we're allowing it, return that signal
        if allow_done and inp == 'done':
            return 'done', None

        try:
            # Split input into two parts (e.g., 'pawn a2' → ['pawn', 'a2'])
            piece, pos = inp.split()

            # Check if the piece and position are valid
            if piece not in VALID_PIECES or not is_valid_position(pos):
                raise ValueError  # Force jump to the error section if invalid

            # Enforce piece limits
            piece_count = list(current_pieces.values()).count(piece)
            if piece_count >= PIECE_LIMITS[piece]:
                print(f"Maximum number of {piece}s ({PIECE_LIMITS[piece]}) reached.")
                continue

            # If all good, return piece name and numeric position
            return piece, parse_position(pos)

        except ValueError:
            # If the user input is invalid (missing space, bad piece, etc.), show this:
            print(" Invalid input. Use 'piece position' (e.g., 'pawn a2'). Try again.")


# Function: Ask for the white piece
def input_white_piece():
    """Ask the user for the white piece and where it’s placed."""
    while True:  # Loop until a valid piece is given
        piece, pos = get_piece_input("Enter white piece and position (e.g., 'pawn a2'): ")
        return piece, pos  # Return immediately after getting valid data


#  Function: Ask for black pieces until user types 'done'
def input_black_pieces(white_pos):
    """Collect black pieces from user input until 'done' is typed."""
    black_pieces = {}  # Use a dictionary to store black pieces with their positions
    print(f"Enter black pieces (e.g., 'rook d5'). Type 'done' when finished. Max {sum(PIECE_LIMITS.values())} pieces.")

    while True:  # Keep looping until the user types 'done'
        piece, pos = get_piece_input("Black piece: ", current_pieces=black_pieces, allow_done=True)

        # If user typed 'done', check if they’ve added any pieces yet
        if piece == 'done':
            if not black_pieces:  # If no black pieces were added yet
                print("Add at least one black piece first.")  # Remind user to add one
                continue  # Keep looping
            break  # Exit the loop if there’s at least one piece

        # Check for invalid placements
        if pos == white_pos:  # Cannot put a black piece on the same square as white
            print("Cannot place a black piece on the white piece.")
        elif pos in black_pieces:  # Prevent duplicate positions
            print("That square is already occupied.")
        else:
            # Save the piece and its position into the dictionary
            black_pieces[pos] = piece

    return black_pieces  # Return the full list of black pieces


#  Function: Check which black pieces can be captured
def can_white_capture(white_piece, white_pos, black_pieces):
    """
    This function figures out which black pieces the white piece can capture.
    It returns a list of (black_piece_type, position).
    """
    capturable = []  # Empty list to store pieces that can be captured
    col, row = white_pos  # Split the white piece’s position into (column, row)

    #  PAWN MOVEMENT
    if white_piece == 'pawn':
        # Non-standard: capture diagonally in all directions
        for dr in [-1, 1]:  # backward and forward
            for dc in [-1, 1]: # left and right
                target = (col + dc, row + dr)  # Row +1 because white pawns move up
                # Check if the new position is still on the board (within 0–7)
                if 0 <= target[0] < 8 and 0 <= target[1] < 8:
                    # If there’s a black piece there, add it to the capturable list
                    if target in black_pieces:
                        capturable.append((black_pieces[target], target))

    #  ROOK MOVEMENT
    elif white_piece == 'rook':
        # Rook moves in straight lines — up, down, right, left
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # Each direction represented by (col_change, row_change)

        # Loop over each direction
        for dc, dr in directions:
            # Rook can move up to 7 squares in a direction
            for step in range(1, 8):
                # Calculate the target position by multiplying step size with direction
                target = (col + dc * step, row + dr * step)

                # Stop if the position goes off the board
                if not (0 <= target[0] < 8 and 0 <= target[1] < 8):
                    break

                # If a black piece is found, add it and stop looking further that way
                if target in black_pieces:
                    capturable.append((black_pieces[target], target))
                    break  # Rook can't "jump" over other pieces

    # Return all pieces that can be captured
    return capturable


#  The main function — where the program starts
def main():
    # Show program title
    print("Chess Capture Checker — White piece can capture black pieces analysis")

    # Step 1: Ask for white piece
    white_piece, white_pos = input_white_piece()

    # Step 2: Ask for black pieces
    black_pieces = input_black_pieces(white_pos)

    # Step 3: Check which black pieces can be captured
    capturable = can_white_capture(white_piece, white_pos, black_pieces)

    # Step 4: Display results
    if capturable:  # If there are capturable pieces
        print(f"Black pieces capturable by the white {white_piece}:")
        for b_piece, pos in capturable:
            # Convert numeric position to standard notation for display
            print(f"{b_piece} at {pos_to_notation(pos)}")
    else:
        # If no pieces can be captured
        print("\n No black pieces can be captured.")


#  This ensures the main() function runs when the file is executed
if __name__ == "__main__":
    main()


    # ASSUMPTIONS / DEVELOPER NOTES
# 1. White piece options: pawn, rook.
# 2. Black pieces are limited to pawn or rook for simplicity.
# 3. Maximum of 8 pawns and 2 rooks per color (standard chess rules).
# 4. Pawn captures diagonally forward only (standard chess rule).
# 5. Rook moves horizontally or vertically, stops at first obstacle (cannot jump).
# 6. Each square can only hold one piece at a time.
# 7. Input format is "piece position" (e.g., 'pawn a2').
# 8. Invalid inputs, duplicate positions, and placing a black piece on the white piece are handled.
# 9. User must enter at least one black piece before typing 'done'.
# 10. Simplifications made to focus on capture detection only; full chess movement rules not implemented.

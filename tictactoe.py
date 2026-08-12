# Tic-Tac-Toe Game

# Function to display the board
def display_board(board):
    print()
    print(" " + board[0] + " | " + board[1] + " | " + board[2])
    print("---|---|---")
    print(" " + board[3] + " | " + board[4] + " | " + board[5])
    print("---|---|---")
    print(" " + board[6] + " | " + board[7] + " | " + board[8])
    print()


# Function to check whether a player has won
def check_winner(board, player):
    winning_combinations = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6)
    ]

    for combination in winning_combinations:
        if (board[combination[0]] == player and
            board[combination[1]] == player and
            board[combination[2]] == player):
            return True

    return False


# Function to check whether the board is full
def check_draw(board):
    return all(position != " " for position in board)


# Main program
board = [" "] * 9

current_player = "X"

print("===== TIC-TAC-TOE GAME =====")
print("Player 1: X")
print("Player 2: O")

while True:

    display_board(board)

    print("Player", current_player, "turn")

    try:
        position = int(input("Enter position (1-9): "))

        if position < 1 or position > 9:
            print("Invalid position! Enter a number from 1 to 9.")
            continue

        position = position - 1

        if board[position] != " ":
            print("Position already occupied! Choose another position.")
            continue

        board[position] = current_player

    except ValueError:
        print("Please enter a valid number.")
        continue

    # Check for winner
    if check_winner(board, current_player):
        display_board(board)
        print("Player", current_player, "wins!")
        break

    # Check for draw
    if check_draw(board):
        display_board(board)
        print("Game Draw!")
        break

    # Change player
    if current_player == "X":
        current_player = "O"
    else:
        current_player = "X"
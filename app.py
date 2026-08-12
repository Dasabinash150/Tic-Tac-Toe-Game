from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# Game board
board = [""] * 9

# Current player
current_player = "X"


# Winning combinations
winning_combinations = [
    [0, 1, 2],
    [3, 4, 5],
    [6, 7, 8],
    [0, 3, 6],
    [1, 4, 7],
    [2, 5, 8],
    [0, 4, 8],
    [2, 4, 6]
]


def check_winner():
    for combination in winning_combinations:
        a, b, c = combination

        if board[a] and board[a] == board[b] == board[c]:
            return board[a]

    return None


def check_draw():
    return all(board)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/move", methods=["POST"])
def move():
    global current_player

    data = request.get_json()
    position = data["position"]

    # Check if position is already occupied
    if board[position] != "":
        return jsonify({
            "error": "Position already occupied"
        })

    # Place X or O
    board[position] = current_player

    # Check winner
    winner = check_winner()

    if winner:
        return jsonify({
            "board": board,
            "winner": winner,
            "draw": False
        })

    # Check draw
    if check_draw():
        return jsonify({
            "board": board,
            "winner": None,
            "draw": True
        })

    # Change player
    current_player = "O" if current_player == "X" else "X"

    return jsonify({
        "board": board,
        "winner": None,
        "draw": False,
        "current_player": current_player
    })


@app.route("/reset", methods=["POST"])
def reset():
    global board, current_player

    board = [""] * 9
    current_player = "X"

    return jsonify({
        "board": board,
        "current_player": current_player
    })


if __name__ == "__main__":
    app.run(debug=True)
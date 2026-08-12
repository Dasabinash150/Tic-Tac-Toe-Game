from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room
import random
import string

app = Flask(__name__)

app.config["SECRET_KEY"] = "tic-tac-toe-secret"

socketio = SocketIO(app, cors_allowed_origins="*")


# Store all active rooms
rooms = {}


def generate_room_code():
    """Generate a 4-character room code."""

    while True:
        code = "".join(
            random.choices(
                string.ascii_uppercase + string.digits,
                k=4
            )
        )

        if code not in rooms:
            return code


def create_game():
    """Create a new game."""

    return {
        "board": [""] * 9,
        "turn": "X",
        "players": {},
        "started": False,
        "winner": None
    }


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


def check_winner(board):

    for a, b, c in winning_combinations:

        if (
            board[a]
            and board[a] == board[b]
            and board[b] == board[c]
        ):
            return board[a]

    return None


def check_draw(board):

    return all(board)


@app.route("/")
def index():

    return render_template("index.html")


# --------------------------------
# CREATE ROOM
# --------------------------------

@socketio.on("create_room")
def create_room(data):

    room_code = generate_room_code()

    game = create_game()

    player_name = data.get("name", "Player 1")

    game["players"][request.sid] = {
        "name": player_name,
        "symbol": "X"
    }

    rooms[room_code] = game

    join_room(room_code)

    emit(
        "room_created",
        {
            "room": room_code,
            "symbol": "X",
            "name": player_name
        }
    )


# --------------------------------
# JOIN ROOM
# --------------------------------

@socketio.on("join_room_game")
def join_game(data):

    room_code = data.get("room", "").upper()
    player_name = data.get("name", "Player 2")

    if room_code not in rooms:

        emit(
            "error_message",
            {"message": "Room not found."}
        )

        return

    game = rooms[room_code]

    if len(game["players"]) >= 2:

        emit(
            "error_message",
            {"message": "Room is already full."}
        )

        return

    game["players"][request.sid] = {
        "name": player_name,
        "symbol": "O"
    }

    game["started"] = True

    join_room(room_code)

    # Tell joining player
    emit(
        "game_joined",
        {
            "room": room_code,
            "symbol": "O",
            "name": player_name
        }
    )

    # Tell both players game has started
    emit(
        "game_started",
        {
            "players": [
                player["name"]
                for player in game["players"].values()
            ],
            "board": game["board"],
            "turn": game["turn"]
        },
        room=room_code
    )


# --------------------------------
# MAKE MOVE
# --------------------------------

@socketio.on("make_move")
def make_move(data):

    room_code = data.get("room")
    position = data.get("position")

    if room_code not in rooms:
        return

    game = rooms[room_code]

    player = game["players"].get(request.sid)

    if not player:
        return

    # Game must have two players
    if not game["started"]:
        emit(
            "error_message",
            {"message": "Waiting for another player."}
        )
        return

    # Check turn
    if player["symbol"] != game["turn"]:
        emit(
            "error_message",
            {"message": "It's not your turn."}
        )
        return

    # Check position
    if game["board"][position] != "":
        emit(
            "error_message",
            {"message": "Position already occupied."}
        )
        return

    # Place move
    game["board"][position] = player["symbol"]

    # Check winner
    winner = check_winner(game["board"])

    if winner:

        game["winner"] = winner

        emit(
            "game_update",
            {
                "board": game["board"],
                "turn": game["turn"],
                "winner": winner,
                "winner_name": player["name"],
                "draw": False
            },
            room=room_code
        )

        return

    # Check draw
    if check_draw(game["board"]):

        emit(
            "game_update",
            {
                "board": game["board"],
                "turn": game["turn"],
                "winner": None,
                "winner_name": None,
                "draw": True
            },
            room=room_code
        )

        return

    # Change turn
    game["turn"] = "O" if game["turn"] == "X" else "X"

    emit(
        "game_update",
        {
            "board": game["board"],
            "turn": game["turn"],
            "winner": None,
            "winner_name": None,
            "draw": False
        },
        room=room_code
    )


# --------------------------------
# RESET GAME
# --------------------------------

@socketio.on("reset_game")
def reset_game(data):

    room_code = data.get("room")

    if room_code not in rooms:
        return

    game = rooms[room_code]

    game["board"] = [""] * 9
    game["turn"] = "X"
    game["winner"] = None

    emit(
        "game_reset",
        {
            "board": game["board"],
            "turn": "X"
        },
        room=room_code
    )


# --------------------------------
# DISCONNECT
# --------------------------------

@socketio.on("disconnect")
def disconnect():

    for room_code, game in list(rooms.items()):

        if request.sid in game["players"]:

            del game["players"][request.sid]

            emit(
                "player_left",
                {
                    "message": "The other player left the game."
                },
                room=room_code
            )

            if len(game["players"]) == 0:
                del rooms[room_code]


if __name__ == "__main__":

    socketio.run(
        app,
        debug=True,
        host="0.0.0.0",
        port=5000
    )
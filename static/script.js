const socket = io();

const cells = document.querySelectorAll(".cell");

const homeScreen =
    document.getElementById("homeScreen");

const waitingScreen =
    document.getElementById("waitingScreen");

const gameScreen =
    document.getElementById("gameScreen");

const playerNameInput =
    document.getElementById("playerName");

const roomInput =
    document.getElementById("roomInput");

const roomCode =
    document.getElementById("roomCode");

const gameRoom =
    document.getElementById("gameRoom");

const statusText =
    document.getElementById("status");

const homeMessage =
    document.getElementById("homeMessage");

const winnerPopup =
    document.getElementById("winnerPopup");

const winnerMessage =
    document.getElementById("winnerMessage");


let mySymbol = "";

let myName = "";

let currentRoom = "";

let gameOver = false;


// ----------------------------
// CREATE ROOM
// ----------------------------

function createRoom() {

    myName =
        playerNameInput.value.trim();

    if (myName === "") {

        homeMessage.textContent =
            "Please enter your name.";

        return;
    }


    socket.emit(
        "create_room",
        {
            name: myName
        }
    );
}


// ----------------------------
// ROOM CREATED
// ----------------------------

socket.on("room_created", data => {

    currentRoom = data.room;

    mySymbol = data.symbol;


    roomCode.textContent =
        currentRoom;


    homeScreen.classList.add("hidden");

    waitingScreen.classList.remove("hidden");


    gameRoom.textContent =
        "Room: " + currentRoom;
});


// ----------------------------
// JOIN ROOM
// ----------------------------

function joinRoom() {

    myName =
        playerNameInput.value.trim();

    const room =
        roomInput.value.trim().toUpperCase();


    if (myName === "") {

        homeMessage.textContent =
            "Please enter your name.";

        return;
    }


    if (room.length !== 4) {

        homeMessage.textContent =
            "Enter a valid 4-character room code.";

        return;
    }


    socket.emit(
        "join_room_game",
        {
            room: room,
            name: myName
        }
    );
}


// ----------------------------
// JOINED ROOM
// ----------------------------

socket.on("game_joined", data => {

    currentRoom = data.room;

    mySymbol = data.symbol;


    waitingScreen.classList.add("hidden");

    homeScreen.classList.add("hidden");

    gameScreen.classList.remove("hidden");


    gameRoom.textContent =
        "Room: " + currentRoom;

    statusText.textContent =
        "Waiting for game to start...";
});


// ----------------------------
// GAME STARTED
// ----------------------------

socket.on("game_started", data => {

    waitingScreen.classList.add("hidden");

    homeScreen.classList.add("hidden");

    gameScreen.classList.remove("hidden");


    data.board.forEach((value, index) => {

        cells[index].textContent =
            value;

    });


    updateTurn(data.turn);

});


// ----------------------------
// MAKE MOVE
// ----------------------------

function makeMove(position) {

    if (gameOver) {
        return;
    }


    socket.emit(
        "make_move",
        {
            room: currentRoom,
            position: position
        }
    );
}


// ----------------------------
// GAME UPDATE
// ----------------------------

socket.on("game_update", data => {

    data.board.forEach((value, index) => {

        cells[index].textContent =
            value;

    });


    // Winner
    if (data.winner) {

        gameOver = true;


        winnerMessage.textContent =
            data.winner_name +
            " Wins!";


        winnerPopup.classList.add("show");


        statusText.textContent =
            data.winner_name +
            " Wins!";


        return;
    }


    // Draw
    if (data.draw) {

        gameOver = true;


        winnerMessage.textContent =
            "It's a Draw!";


        winnerPopup.classList.add("show");


        statusText.textContent =
            "Game Draw!";


        return;
    }


    updateTurn(data.turn);

});


// ----------------------------
// TURN
// ----------------------------

function updateTurn(turn) {

    if (turn === mySymbol) {

        statusText.textContent =
            "Your Turn (" +
            mySymbol +
            ")";

    } else {

        statusText.textContent =
            "Opponent's Turn (" +
            turn +
            ")";

    }
}


// ----------------------------
// ERROR
// ----------------------------

socket.on("error_message", data => {

    alert(data.message);

});


// ----------------------------
// RESET
// ----------------------------

function resetGame() {

    socket.emit(
        "reset_game",
        {
            room: currentRoom
        }
    );

}


// ----------------------------
// RESET RESPONSE
// ----------------------------

socket.on("game_reset", data => {

    data.board.forEach((value, index) => {

        cells[index].textContent =
            value;

    });


    gameOver = false;


    winnerPopup.classList.remove("show");


    updateTurn(data.turn);

});


// ----------------------------
// PLAY AGAIN
// ----------------------------

function playAgain() {

    resetGame();

}


// ----------------------------
// PLAYER LEFT
// ----------------------------

socket.on("player_left", data => {

    alert(data.message);

    gameOver = true;

});
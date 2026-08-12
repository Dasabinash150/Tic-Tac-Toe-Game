const cells = document.querySelectorAll(".cell");

const statusText = document.getElementById("status");

const winnerPopup = document.getElementById("winnerPopup");

const winnerMessage = document.getElementById("winnerMessage");

const nameScreen = document.getElementById("nameScreen");

const game = document.getElementById("game");

let gameOver = false;

let playerXName = "";

let playerOName = "";


// Start Game
function startGame() {

    playerXName =
        document.getElementById("playerX").value.trim();

    playerOName =
        document.getElementById("playerO").value.trim();


    // Check names
    if (playerXName === "" || playerOName === "") {

        alert("Please enter both player names.");

        return;
    }


    // Hide name screen
    nameScreen.style.display = "none";

    // Show game
    game.style.display = "block";


    statusText.textContent =
        playerXName + "'s Turn (X)";
}


// Make Move
function makeMove(position) {

    if (gameOver) {
        return;
    }


    fetch("/move", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({
            position: position
        })

    })

    .then(response => response.json())

    .then(data => {

        if (data.error) {

            alert(data.error);

            return;
        }


        // Update board
        data.board.forEach((value, index) => {

            cells[index].textContent = value;

        });


        // Winner
        if (data.winner) {

            let winnerName;

            if (data.winner === "X") {

                winnerName = playerXName;

            } else {

                winnerName = playerOName;

            }


            statusText.textContent =
                winnerName + " Wins!";


            winnerMessage.textContent =
                winnerName + " Wins!";


            winnerPopup.classList.add("show");


            gameOver = true;

            return;
        }


        // Draw
        if (data.draw) {

            statusText.textContent =
                "Game Draw!";

            winnerMessage.textContent =
                "It's a Draw!";

            winnerPopup.classList.add("show");

            gameOver = true;

            return;
        }


        // Next player
        if (data.current_player === "X") {

            statusText.textContent =
                playerXName + "'s Turn (X)";

        } else {

            statusText.textContent =
                playerOName + "'s Turn (O)";
        }

    })

    .catch(error => {

        console.error("Error:", error);

    });
}


// Restart current game
function resetGame() {

    fetch("/reset", {

        method: "POST"

    })

    .then(response => response.json())

    .then(data => {

        // Clear board
        data.board.forEach((value, index) => {

            cells[index].textContent = value;

        });


        statusText.textContent =
            playerXName + "'s Turn (X)";


        gameOver = false;


        // Hide popup
        winnerPopup.classList.remove("show");

    })

    .catch(error => {

        console.error("Error:", error);

    });
}


// Play Again
function playAgain() {

    resetGame();

}
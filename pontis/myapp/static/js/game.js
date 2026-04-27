// global game options
let gameOptions = {
    platformStartSpeed: 350,
    spawnRange: [300, 700],
    playerGravity: 700,
    jumpForce: 650,
    playerStartPosition: 200,
    jumps: 1
}

const phaserConfig = {
    type: Phaser.AUTO,
    parent: "game",
    width: 1280,
    height: 720,
    backgroundColor: "#5DACD8",

    physics: {
        default: "arcade",
        arcade: {
            gravity: {y: gameOptions.playerGravity},
            fps: 60,
            debug: false
        }
    },

    scene: {
        init: initScene,
        preload: preloadScene,
        create: createScene,
        update: updateScene
    }
};

let currentScore = 0;
let questionCount = 0;
let totalQuestions = 10;
let gameOver = false;

const game = new Phaser.Game(phaserConfig);

var smallerClouds, largerClouds;

function initScene() {}

function preloadScene() {
    this.load.image("largerClouds", "/static/game-images/largerClouds.png");
    this.load.image("smallerClouds", "/static/game-images/smallerClouds.png");
    this.load.image("player", "/static/game-images/player.png");
    this.load.image("smallPillar", "/static/game-images/smallPillar.png");
    this.load.image("largePillar", "/static/game-images/largePillar.png");
}

function createScene() {
    
    // CLOUDS
    largerClouds = this.add.tileSprite(640, 200, 1280, 400, "largerClouds");
    smallerClouds = this.add.tileSprite(640, 200, 1280, 400, "smallerClouds");

    const groundHeight = 80;
    const groundY = 720 - groundHeight;

    const groundGraphics = this.add.graphics();

    // CREATING THE GROUND
    // dirt look of the ground with a grass layer on top
    groundGraphics.fillStyle(0xC8A96E);
    groundGraphics.fillRect(0, 4, 1280, groundHeight - 4);
    groundGraphics.fillStyle(0x5A9E3A);
    groundGraphics.fillRect(0, 0, 1280, 16);

    groundGraphics.generateTexture("ground", 1280, groundHeight);
    groundGraphics.destroy();

    this.ground = this.add.tileSprite(640, groundY + groundHeight / 2, 1280, groundHeight, "ground");
    this.physics.add.existing(this.ground, true);

    // ADDING THE PLAYER
    this.playerJumps = 0;
    this.player = this.physics.add.sprite(gameOptions.playerStartPosition, 500, "player");
    this.player.setGravityY(gameOptions.playerGravity);
    this.player.body.setCollideWorldBounds(true);

    // collider between player and ground
    this.physics.add.collider(this.player, this.ground);

    // ADDING SMALL PILLAR & PHYSICS
    this.pillar = this.physics.add.sprite(1600, 640, "smallPillar");
    this.pillar.setOrigin(0.5, 1);
    this.pillar.body.setImmovable(true);
    this.pillar.body.setAllowGravity(false);

    // LARGE PILLAR FOR QUESTIONS
    this.questionPillar = this.physics.add.sprite(1300, 640, "largePillar");
    this.questionPillar.setOrigin(0.5, 1);
    this.questionPillar.body.setImmovable(true);
    this.questionPillar.body.setAllowGravity(false);

    // overlap instead of collider to tie into function
    this.physics.add.overlap(this.player, this.questionPillar, handleQuestionStart, null, this);

    // INPUT FROM MOUSE, click to jump
    this.input.on("pointerdown", jump, this);

    // allows the player to make contact with pillar
    this.physics.add.collider(this.player, this.pillar);
}

function jump() {
    if(this.player.body.touching.down){
        this.player.setVelocityY(gameOptions.jumpForce * -1);
    }
}

function updateScene() {
    if (gameOver) return;
    if (this.isQuestionActive) return;

    largerClouds.tilePositionX += 1;
    smallerClouds.tilePositionX += 0.5;
    this.ground.tilePositionX += 3;

    if (this.pillar) {
        this.pillar.x -= 4; // syncs with the ground movement


        if (this.pillar.x < -100) {
            this.pillar.x = 1600;
        }
    }

    if (this.questionPillar) {
        this.questionPillar.x -= 4;

        if (this.questionPillar.x < -100) {
            this.questionPillar.x = 1500;
        }
    }

}

function handleQuestionStart(player, questionPillar) {
    if (gameOver) return;
    
    const scene = player.scene;
    
    if (scene.isQuestionActive) return;    

    scene.physics.pause();
    scene.isQuestionActive = true;

    player.setTint(0xff0000);
    
    getQuestion();

}

function getCSRFToken() {
    return document.cookie
        .split('; ')
        .find(row => row.startsWith('csrftoken='))
        ?.split('=')[1];
}

let currentQuestion = null;
let selectedAnswer = null;

function resumeGame() {
    document.getElementById("question-overlay").style.display = "none";
    document.querySelector("button[onclick='submitSelectedAnswer()']").disabled = false;

    if (document.getElementById("question-overlay").dataset.locked === "true") {
        document.getElementById("question-overlay").dataset.locked = "false";
    }

    const scene = game.scene.scenes[0];
    scene.physics.resume();
    scene.isQuestionActive = false;

    scene.player.clearTint();
    scene.questionPillar.x = 2500;

    selectedAnswer = null;
    document.getElementById("choices-container").innerHTML = "";
    document.getElementById("feedback-box").innerHTML = "";
}

// populating the UI with question data from API endpoint

async function getQuestion() {
    const params = new URLSearchParams(window.location.search);

    const lessonId = params.get("lesson_id");
    const moduleId = params.get("module_id");

    let url;

    if (lessonId && lessonId !== "null") {
        url = `/get-question/?lesson_id=${lessonId}`;
    } else if (moduleId && moduleId !== "null") {
        url = `/get-question/?module_id=${moduleId}`;
    } else {
        console.error("No valid lesson_id or module_id found");
        return;
    }

    console.log("FETCHING:", url);

    const res = await fetch(url);
    const data = await res.json();

    currentQuestion = data;
    showQuestion(data);

    console.log("QUESTION DATA:", data);
}

function showQuestion(data) {
    document.getElementById("question-counter").innerText =
        `Question ${questionCount + 1} / ${totalQuestions}`;
    const overlay = document.getElementById("question-overlay");
    const questionText = document.getElementById("question-text");
    const topicLine = document.getElementById("topic-line");
    const choicesContainer = document.getElementById("choices-container");

    overlay.style.display = "block";

    questionText.innerText = data.prompt;

    choicesContainer.innerHTML = "";

    data.choices.forEach(choice => {
        const label = document.createElement("label");
        label.className = "answer-option";

        const input = document.createElement("input");
        input.type = "radio";
        input.name = "answer";
        input.value = choice;

        input.onclick = () => {
            selectedAnswer = choice;
        };

        label.appendChild(input);
        label.appendChild(document.createTextNode(choice));

        choicesContainer.appendChild(label);
    });
}

async function submitSelectedAnswer() {
    if (!selectedAnswer) return alert("Select an answer!");

    const res = await fetch('/submit-answer/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({
            question_id: currentQuestion.id,
            selected_answer: selectedAnswer
        })
    });

    document.querySelector("button[onclick='submitSelectedAnswer()']").disabled = true;
    document.getElementById("question-overlay").dataset.locked = "true";

    const result = await res.json();

    const feedbackBox = document.getElementById("feedback-box");

    if (result.correct) {
        currentScore += result.points;
        feedbackBox.innerHTML = `
            <div class="feedback-box feedback-correct">
                Correct! +${result.points} points
            </div>
            <div class="explanation-box">
                ${result.explanation}
            </div>
        `;
    } else {
        feedbackBox.innerHTML = `
            <div class="feedback-box feedback-wrong">
                Incorrect
            </div>
            <div class="explanation-box">
                ${result.explanation}
            </div>
        `;
    }

    if (questionCount + 1 >= totalQuestions) {
        gameOver = true;

        const scene = game.scene.scenes[0];
        scene.physics.pause();

        document.getElementById("question-overlay").style.display = "none";

        finishGame();
        return;
    }

    questionCount++;

}

async function endGame() {
    await fetch('/end-game/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({
            score: currentScore
        })
    });
}

async function finishGame() {
    console.log("FINISH GAME CALLED");
    const res = await fetch('/end-game/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        },
        body: JSON.stringify({
            score: currentScore,
            lesson_id: new URLSearchParams(window.location.search).get("lesson_id")
        })
    });

    const data = await res.json();

    // update LP in ui
    const lpEl = document.getElementById("lp-display");
    if (lpEl) {
        lpEl.innerText = data.lp;
    }

    alert(`Game finished! You earned ${data.final_score} LP`);

    window.location.href = "/lessons/";
}

function exitGame() {
    if (confirm(`Exit game?  You will lose current progress and LP earned this run.`)) {
        window.location.href = "/lessons/";
    }
}
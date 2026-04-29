// global game options
let gameOptions = {
    platformStartSpeed: 350,
    spawnRange: [300, 700],
    playerGravity: 700,
    jumpForce: 650,
    playerStartPosition: 200,
    jumps: 1,
    pillarSpeed: 4,
    minPillarGap: 450,
    maxExtraGap: 350,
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

const PILLAR_TYPES = [
    { key: "small",  texture: "smallPillar", jumpable: true, width: 30, height: 18  },
    { key: "medium", texture: "mediumPillar", jumpable: true, width: 50, height: 55  },
    { key: "large",  texture: "largePillar", jumpable: false, width: 71, height: 105 },
];

const PILLAR_WEIGHTS = [2, 3, 1];

function pickRandPillarType() {
    const total = PILLAR_WEIGHTS.reduce((a, b) => a + b, 0);
    let r = Math.random() * total;
    for (let i = 0; i < PILLAR_TYPES.length; i++) {
        r -= PILLAR_WEIGHTS[i];
        if (r <= 0) return PILLAR_TYPES[i];
    }

    return PILLAR_TYPES[0];
}

function initScene() {}

function preloadScene() {
    this.load.image("largerClouds", "/static/game-images/largerClouds.png");
    this.load.image("smallerClouds", "/static/game-images/smallerClouds.png");
    this.load.image("player", "/static/game-images/player.png");
    this.load.image("smallPillar", "/static/game-images/smallPillar.png");
    this.load.image("mediumPillar", "/static/game-images/mediumPillar.png");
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

    // PILLARS
    this.pillars = this.physics.add.staticGroup();

    let spawnX = 1500;
    for (let i = 0; i < 3; i++) {
        spawnPillar.call(this, spawnX);
        spawnX += Phaser.Math.Between(
            gameOptions.minPillarGap,
            gameOptions.minPillarGap + gameOptions.maxExtraGap
        );
    }

    this.furthestPillarX = spawnX;

    this.physics.add.collider(
        this.player,
        this.pillars,
        onPillarCollide,
        () => true,
        this
    );
    this.input.on("pointerdown", jump, this);
}

function spawnPillar(x) {
    const type = pickRandPillarType();
    const pillarY = 640 - type.height;

    const pillar = this.pillars.create(x, pillarY, type.texture);
    pillar.setOrigin(0, 0);
    
    pillar.body.setSize(type.width, type.height);
    pillar.body.setOffset(0, 0);
    pillar.body.position.x = x;
    pillar.body.position.y = pillarY;
    

    pillar.pillarData = type;
    return pillar;
}

function jump() {
    if(this.player.body.touching.down || this.player.body.blocked.down){
        this.player.setVelocityY(gameOptions.jumpForce * -1);
    }
}

function onPillarCollide(player, pillar) {
    const scene = player.scene;
    if (scene.isQuestionActive || gameOver) return;

    const playerBottom = player.body.y + player.body.height;
    const pillarTop = pillar.body.position.y;
    const landedOnTop = playerBottom <= pillarTop + 10;

    if (landedOnTop && pillar.pillarData.jumpable) return;

    scene.physics.pause();
    scene.isQuestionActive = true;
    player.setTint(0xff0000);
    scene.activePillar = pillar;
    getQuestion();
}

function updateScene() {
    if (gameOver) return;
    if (this.isQuestionActive) return;

    largerClouds.tilePositionX += 1;
    smallerClouds.tilePositionX += 0.5;
    this.ground.tilePositionX += gameOptions.pillarSpeed;

    let furthestX = 0;

    this.pillars.getChildren().forEach(pillar => {
        pillar.x -= gameOptions.pillarSpeed;

        pillar.body.position.x = pillar.x;
        pillar.body.position.y = pillar.y;

        if (pillar.x > furthestX) furthestX = pillar.x;

        if (pillar.x < -300) {
            const type = pickRandPillarType();
            pillar.setTexture(type.texture);
            pillar.pillarData = type;

            const newX = furthestX + Phaser.Math.Between(
                gameOptions.minPillarGap,
                gameOptions.minPillarGap + gameOptions.maxExtraGap
            );
            const newY = 640 - type.height;

            pillar.x = newX;
            pillar.y = newY;
            pillar.body.setSize(type.width, type.height);
            pillar.body.setOffset(0, 0);
            pillar.body.position.x = newX;
            pillar.body.position.y = newY;

            if (newX > furthestX) furthestX = newX;
        }
    });

    this.furthestPillarX = furthestX;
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

    if (scene.activePillar) {
        const pushX = scene.furthestPillarX + gameOptions.minPillarGap;
        const pushY = 640 - scene.activePillar.pillarData.height;
        scene.activePillar.x = pushX;
        scene.activePillar.y = pushY;
        scene.activePillar.body.x = pushX;
        scene.activePillar.body.y = pushY;
        scene.activePillar = null;
    }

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
            score: currentScore,
            lesson_id: new URLSearchParams(window.location.search).get("lesson_id")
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
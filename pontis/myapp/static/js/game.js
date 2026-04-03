// global game options
let gameOptions = {
    platformStartSpeed: 350,
    spawnRange: [300, 700],
    playerGravity: 900,
    jumpForce: 400,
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

const game = new Phaser.Game(phaserConfig);

var smallerClouds, largerClouds;

function initScene() {}

function preloadScene() {
    this.load.image("largerClouds", "/static/icons/largerClouds.png");
    this.load.image("smallerClouds", "/static/icons/smallerClouds.png");
    this.load.image("player", "/static/icons/player.png");

}

function createScene() {
    largerClouds = this.add.tileSprite(640, 200, 1280, 400, "largerClouds");
    smallerClouds = this.add.tileSprite(640, 200, 1280, 400, "smallerClouds");

    const groundHeight = 80;
    const groundY = 720 - groundHeight;

    const groundGraphics = this.add.graphics();

    // dirt look of the ground with a grass layer on top
    groundGraphics.fillStyle(0xC8A96E);
    groundGraphics.fillRect(0, 4, 1280, groundHeight - 4);
    groundGraphics.fillStyle(0x5A9E3A);
    groundGraphics.fillRect(0, 0, 1280, 16);


    groundGraphics.generateTexture("ground", 1280, groundHeight);
    groundGraphics.destroy();

    this.ground = this.add.tileSprite(640, groundY + groundHeight / 2, 1280, groundHeight, "ground");
    this.physics.add.existing(this.ground, true);

    // adding the player to the scene
    this.playerJumps = 0;
    this.player = this.physics.add.sprite(gameOptions.playerStartPosition, 360, "player");
    this.player.setGravityY(gameOptions.playerGravity);

    // collider between player and ground
    this.physics.add.collider(this.player, this.ground);

    // input from mouse
    this.input.on("pointerdown", jump, this);

}

function jump() {
    if(this.player.body.touching.down){
        this.player.setVelocityY(gameOptions.jumpForce * -1);
    }
}

function updateScene() {
    largerClouds.tilePositionX += 1;
    smallerClouds.tilePositionX += 0.5;
    this.ground.tilePositionX += 3;
}

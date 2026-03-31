let game;
 
// global game options
let gameOptions = {
    platformStartSpeed: 350,
    spawnRange: [300, 700],
    playerGravity: 900,
    jumpForce: 400,
    playerStartPosition: 200,
    jumps: 1
}

window.onload = function() {
 
    let gameConfig = {
        type: Phaser.AUTO,
        width: 1334,
        height: 750,
        parent: "game-canvas",
        scene: playGame,
        backgroundColor: 0x444444,
 
        // physics settings
        physics: {
            default: "arcade"
        }
    }
    game = new Phaser.Game(gameConfig);
    window.focus();
    // resize();
    // window.addEventListener("resize", resize, false);
}
 
// playGame scene
class playGame extends Phaser.Scene{
    constructor(){
        super("PlayGame");
    }

    preload(){
        this.load.image("player", "/static/icons/player.png");
        this.load.image("ground", "ground.png");
    }

    create(){
    
        this.playerJumps = 0;
 
        // adding the player, setting its gravity and height
        this.player = this.physics.add.sprite(gameOptions.playerStartPosition, game.config.height / 2, "player");
        this.player.setGravityY(gameOptions.playerGravity);
        
        // adding a solid and immovable image to be the ground
        this.ground = this.physics.add.staticImage(game.config.width / 2, 700, "ground");
        this.ground.setDisplaySize(game.config.width, 50);
        this.ground.refreshBody();

        // setting collisions between the player and the ground to enable jumping, etc.
        this.physics.add.collider(this.player, this.ground);
 
        // checks for user input, will switch to up/down arrows
        this.input.on("pointerdown", this.jump, this);
    }

    // just in case player falls off the screen
    update(){
        if(this.player.y > game.config.height){
            this.scene.restart();
        }
    }
 
    // player jumps as long as it starts out on the ground
    jump(){
        if(this.player.body.touching.down) {
            this.player.setVelocityY(gameOptions.jumpForce * -1);
        }
    }
    
}

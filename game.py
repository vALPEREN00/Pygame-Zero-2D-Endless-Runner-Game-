from pgzhelper import *
import random
import pgzrun

WIDTH = 800
HEIGHT = 600
TITLE = 'Ninja Endless Runner'

class Game:
    def __init__(self):
        self.menu_state_active = True
        self.show_instructions = False
        self.music_state_on = False
        self.play_button = Rect(300, 200, 200, 80)
        self.music_button = Rect(300, 320, 200, 80)
        self.exit_button = Rect(300, 440, 200, 80)

        # Background
        self.background = Actor('background')

        # Runner
        self.ninja = Actor('ninja')
        self.ninja.x = 100
        self.ninja.y = 445
        self.velocity = 0
        self.gravity = 0.7

        # Knife
        self.knife = Actor('knife')
        self.knife_speed = 10
        self.knife.x = 50
        self.knife.y = 435
        self.knife_visible = False  #Without press space knife isn't visible

        # Score
        self.score = 0

        # Game over and won states
        self.game_over = False
        self.game_won = False

        # Obstacles and enemies
        self.obstacles = [
            Actor('spike', (random.randint(900, 950), 485)),
            Actor('cactus', (random.randint(900, 950), 470))
        ]
        self.enemies = [
            Actor('fly', (random.randint(850, 900), 435)),
            Actor('bee', (random.randint(850, 900), 435))
        ]
        #Enemies & obstacles randomly spawn on fixed range
        self.chosen_enemies = random.choice(self.enemies)
        self.chosen_obstacle = random.choice(self.obstacles)

        # Ninja & enemies animation
        self.ninja.images = ['run1', 'run2', 'run3', 'run4', 'run5', 'run6', 'run7', 'run8', 'run9', 'run10']
        self.enemies[0].images = ['fly', 'fly2', 'fly3', 'fly4', 'fly5', 'fly6']
        self.enemies[1].images = ['bee', 'bee2', 'bee3', 'bee4', 'bee5', 'bee6']

    def draw(self):
        screen.clear()

        # Menu Screen
        if self.menu_state_active:
            screen.draw.text('Ninja Runner', (250, 80), fontsize=65, color='white')
            screen.draw.filled_rect(self.play_button, 'blue')
            screen.draw.text('PLAY', (350, 220), fontsize=50, color='white')
            screen.draw.filled_rect(self.music_button, 'brown')
            screen.draw.text('Music:' + ("On" if self.music_state_on else "Off"), (310, 340), fontsize=45, color='white')
            screen.draw.filled_rect(self.exit_button, 'red')
            screen.draw.text('EXIT', (320, 460), fontsize=50, color='white')

            # Açıklama ekranı
            if self.show_instructions:
                screen.draw.filled_rect(Rect(30, 150, 700, 400), (87,97,241)) 
                screen.draw.text('Game Instructions:', (200, 180), fontsize=50, color='white')
                screen.draw.text('Press Up to Jump and you can pass the obstacles', (50, 240), fontsize=30, color='white')
                screen.draw.text('Press Space to Throw Knife and destroy the enemies', (50, 280), fontsize=30, color='white')
                screen.draw.text('Destroying enemies gives you 10 points.', (50, 320), fontsize=30, color='white')
                screen.draw.text('When you reach 150 points, you win the game.', (50, 360), fontsize=30, color='white')
                screen.draw.text('PRESS G TO START GAME!',(200,420),fontsize = 50 , color = 'green')

        else:
            self.background.draw()
            screen.draw.filled_rect(Rect(0, 500, 800, 600), (71, 34, 18))

            # Draw game elements
            self.ninja.draw()
            if self.knife_visible:
                self.knife.draw()

            self.chosen_obstacle.draw()
            self.chosen_enemies.draw()

            screen.draw.text(f"Score: {self.score}", (20, 20), fontsize=30, color="white")

        # Winning screen
        if self.score >= 150:
            screen.draw.filled_rect(Rect(0, 0, 800, 800), (34, 128, 60))
            screen.draw.text("YOU WIN!", center=(WIDTH / 2, HEIGHT / 3), fontsize=60, color='yellow')
            screen.draw.text(f"Score: {self.score}", center=(WIDTH / 2, HEIGHT / 3 - 50), fontsize=50, color='white')
            screen.draw.text("Press R to retry", center=(WIDTH / 2, HEIGHT / 2), fontsize=40, color='white')
            screen.draw.text("Press Q to go to menu", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=40, color='white')

        # Game over screen
        elif self.game_over:
            screen.draw.filled_rect(Rect(0, 0, 800, 800), (91, 2, 11))
            screen.draw.text('GAME OVER', center=(WIDTH / 2, HEIGHT / 3), fontsize=60, color='red')
            screen.draw.text(f"Score: {self.score}", center=(WIDTH / 2, HEIGHT / 3 - 50), fontsize=50, color='white')
            screen.draw.text("Press R to retry", center=(WIDTH / 2, HEIGHT / 2), fontsize=40, color='white')
            screen.draw.text("Press Q to go to menu", center=(WIDTH / 2, HEIGHT / 2 - 50), fontsize=40, color='white')

    def update(self):
        if self.menu_state_active:
            return

        # Winning and Losing Screen buttons
        if self.game_over:
            if keyboard.r:
                self.reset_game()
            if keyboard.q:
                self.reset_game_to_menu()
            return

        if self.score >= 150:
            if not self.game_won:
                sounds.complete_game.play()
                self.game_won = True
            if keyboard.r:
                self.reset_game()
            if keyboard.q:
                self.reset_game_to_menu()
            return

        # Jumping mechanics
        if self.ninja.y < 445:
            self.ninja.image = 'jump'
        else:
            self.ninja.next_image()

        if keyboard.up and self.ninja.y == 445:
            self.velocity = -15
            sounds.jump.play()
        self.ninja.y += self.velocity
        self.velocity += self.gravity

        if self.ninja.y > 445:
            self.velocity = 0
            self.ninja.y = 445

        # Throwing knife mechanics
        if keyboard.space and not self.knife_visible:
            sounds.throw_knife.play()
            self.knife.x = self.ninja.x - 50
            self.knife.y = self.ninja.y - 10
            self.knife_visible = True

        # Moving the knife
        if self.knife_visible:
            self.knife.x += self.knife_speed

        # When the knife goes off screen then it does visible and returns to first position
        if self.knife.x > WIDTH:
            self.knife_visible = False
            self.knife.x = self.ninja.x - 50

        # Knife collision mechanics
        if self.knife_visible and self.knife.colliderect(self.chosen_enemies):
            sounds.kill.play()
            self.score += 10
            sounds.score.play()
            self.knife_visible = False
            self.knife.x = self.ninja.x - 50
            self.chosen_enemies = random.choice(self.enemies)
            self.chosen_enemies.x = random.randint(850, 900)

        # Move obstacles and enemies
        self.chosen_enemies.next_image()
        self.chosen_obstacle.x -= 6
        self.chosen_enemies.x -= 6

        # When obstacle & enemies go off-screen , they randomly spawned again in a fixed range
        if self.chosen_enemies.x < -50:
            self.chosen_enemies = random.choice(self.enemies)
            self.chosen_enemies.x = random.randint(850, 900)
        if self.chosen_obstacle.x < -50:
            self.chosen_obstacle = random.choice(self.obstacles)
            self.chosen_obstacle.x = random.randint(900, 950)

        # Check for collisions
        if self.ninja.colliderect(self.chosen_obstacle) or self.ninja.colliderect(self.chosen_enemies):
            self.game_over = True
            sounds.game_over.play()

    #Mouse click control funciton
    def on_mouse_down(self, pos):
        if self.menu_state_active:
            if self.play_button.collidepoint(pos):
                self.show_instructions = True  # Açıklama ekranını göster
            elif self.music_button.collidepoint(pos):
                self.music_state_on = not self.music_state_on
                if self.music_state_on:
                    music.play('bg_music')
                else:
                    music.stop()
            elif self.exit_button.collidepoint(pos):
                quit()

    def reset_game(self):
        # Reset game state for restarting
        self.game_over = False
        self.game_won = False
        self.score = 0
        self.ninja.x, self.ninja.y = 100, 445
        self.chosen_enemies = random.choice(self.enemies)
        self.chosen_enemies.x = random.randint(850, 900)
        self.chosen_obstacle = random.choice(self.obstacles)
        self.chosen_obstacle.x = random.randint(900, 950)
        self.knife_visible = False
        self.knife.x = self.ninja.x - 10

    def reset_game_to_menu(self):
        # Reset the game and go back to the main menu
        self.menu_state_active = True
        self.game_over = False
        self.game_won = False
        self.score = 0
        self.ninja.x, self.ninja.y = 100, 445
        self.chosen_enemies = random.choice(self.enemies)
        self.chosen_enemies.x = random.randint(850, 900)
        self.chosen_obstacle = random.choice(self.obstacles)
        self.chosen_obstacle.x = random.randint(900, 950)
        self.knife_visible = False
        self.knife.x = self.ninja.x - 10


# Create a game object
game = Game()

def draw():
    game.draw()

def update():
    game.update()

def on_mouse_down(pos):
    game.on_mouse_down(pos)

def on_key_down():
    if game.show_instructions and keyboard.g:
        game.show_instructions = False
        game.menu_state_active = False

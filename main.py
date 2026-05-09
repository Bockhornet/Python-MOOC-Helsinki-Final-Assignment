# Complete your game here

import pygame                       
from random import randint

class MOOC_Jumper:
    def __init__(self):
        pygame.init()

        self.load_image_data()
        self.set_initial_values()
        
        pygame.display.set_caption("MOOC Jumper")
        self.clock = pygame.time.Clock()

        self.new_game()
        self.run_game()

    #Load images and store measurments
    def load_image_data(self) -> None:
        self.image_data = {}
        for name in ["coin", "door", "monster", "robot"]:
            self.image_data[name] = {"picture": pygame.image.load(name + ".png")}
            self.image_data[name].update({"width": self.image_data[name]["picture"].get_width(),
                                     "height": self.image_data[name]["picture"].get_height()})    

    #Set initial values for constants
    def set_initial_values(self) -> None:
        self.screen_width, self.screen_height = 640, 480
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

        self.y_max = self.screen_height - self.image_data["robot"]["height"]        
        self.x_max = self.screen_width - self.image_data["robot"]["width"]
        self.robot_x = 0
        self.robot_y = self.screen_height-self.image_data["robot"]["height"]

        self.object = {"coin": [], "monster": [], "door": []}       #used for storing informtion about every object except the robot
        self.coins_collected = 0
        self.difficult_increase = 0

        self.jump_height = self.screen_height//7
        self.gravity = self.screen_height//600
        self.activation_timer = 0
        
        self.background_color = (75,75,75)
        self.game_font = pygame.font.SysFont("Arial", 24)
        self.display_points_x = self.screen_width - 125
        self.display_points_y = 12

    #displays information to player anout the game before starting the game
    def new_game(self) -> None:
        text_list = ["Try collect as many coins as possible.", "Monsters will steal coins from you.", "Doors will push you to the left.", 
                    "Jumping is the only possible movement.", "Use the SPACEBAR to jump.", "If you are pushed out off the screen the game is over.",
                    "Hit the SPACEBAR to start."]
        while True:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        return

                if event.type == pygame.QUIT:
                    exit()
            self.screen.fill((255, 255, 255))
            for index, text in enumerate(text_list):
                active_text = self.game_font.render(text, True, (0, 0, 0))
                self.screen.blit(active_text, (self.screen_width/10, self.screen_height/4+active_text.get_height()*index))
            self.screen.blit(self.image_data["robot"]["picture"], (self.screen_width/2-self.image_data["robot"]["width"]/2, self.screen_height*4/5-self.image_data["robot"]["height"]/2))   

            pygame.display.flip()
            self.clock.tick(60)

    #main loop. First checks for user inputs, then calculate changes in the game, then draws the changes
    def run_game(self) -> None:
        while True:
            self.user_activity()
            self.changes()
            self.draw_game_frame()

    #checks user iputs. Only space bar or exit the program are checked for
    def user_activity(self) -> None:        
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.robot_y -= self.jump_height
                    self.gravity = 1

            if event.type == pygame.QUIT:
                exit()

    #all logic of the objects per frame on the display
    def changes(self) -> None:
        self.robot_movement()
        self.coins_movement()
        self.monster_movement()
        self.door_movement() 

    #prints the movments of objects on the display
    def draw_game_frame(self) -> None:     
        self.screen.fill(self.background_color)
        self.background_color = (75,75,75)
        for coin in self.object["coin"]:
            self.screen.blit(self.image_data["coin"]["picture"], (coin["x"], coin["y"]))
        for monster in self.object["monster"]:
            self.screen.blit(self.image_data["monster"]["picture"], (monster["x"], monster["y"]))
        for door in self.object["door"]:
            self.screen.blit(self.image_data["door"]["picture"], (door["x"], door["y"]))
        self.screen.blit(self.image_data["robot"]["picture"], (self.robot_x, self.robot_y))
        text = self.game_font.render(f"Coins: {self.coins_collected}", True, (255, 0, 0))
        self.screen.blit(text, (self.display_points_x, self.display_points_y))    
        pygame.display.flip()
        self.clock.tick(60)

    def robot_movement(self) -> None:
        self.robot_x += 0.2
        if self.robot_x <= -self.image_data["robot"]["width"]*0.9:
            self.game_over()

        self.activation_timer += 1   

        if self.activation_timer % 10 == 0:      #creates a downward movement, towards the bottom of the screan
            self.robot_y += self.gravity

        self.robot_x = min(self.robot_x, self.x_max)
        self.robot_y = max(self.robot_y, 0)
        self.robot_y = min(self.robot_y, self.y_max)
        if self.robot_y == self.y_max:
            self.gravity = 1
        else:
            self.gravity *= 1.05         #creates a simple gravity feeling in the downward movemnt

    def coins_movement(self) -> None:
        if randint(1,300) == 1 and len(self.object["coin"]) < 2:
            self.first_spawn("coin", -1)
        for index, coin in enumerate(self.object["coin"]):
            if coin["x"] < 0:
                self.respawn("coin", index)
            coin["x"] += coin["x_speed"]
        if self.collision_check("coin"): 
            self.coins_collected += 1

    def monster_movement(self) -> None:
        if randint(1,1200) == 1 and len(self.object["monster"]) < 1:
            self.first_spawn("monster", -2)
        for index, monster in enumerate(self.object["monster"]):
            if monster["x"] < 0:
                self.respawn("monster", index)
            monster["x"] += monster["x_speed"]
        if self.collision_check("monster"):
            self.coins_collected -= 5
            self.coins_collected = max(self.coins_collected, 0)
        
    def door_movement(self) -> None:
        if self.activation_timer % 1200 == 0:
            self.difficult_increase += 1
        if randint(1,600) == 1 and len(self.object["door"]) < (1+self.difficult_increase):
            self.first_spawn("door", -1)
        for index, door in enumerate(self.object["door"]):
            if door["x"] < 0:
                self.respawn("door", index)
            door["x"] += door["x_speed"]
        if self.collision_check("door"):
            self.robot_x -= self.image_data["robot"]["width"]

    def first_spawn(self, shape: str, speed: int)-> None:
        self.object[shape].append({"x": self.screen_width+randint(2,self.image_data[shape]["width"]*5), 
                                        "y": randint(0, self.screen_height-self.image_data[shape]["height"]), 
                                        "x_speed": speed})

    def respawn(self, shape: str, index: int) -> None:  
        self.object[shape][index]["x"] = self.screen_width+randint(2,self.image_data[shape]["width"]*5)
        self.object[shape][index]["y"] = randint(0, self.screen_height-self.image_data[shape]["height"])

    def collision_check(self, shape: str) -> bool:
        dark_edge = 10                      #the pictures feel larger in the game then they look, this is to make the robot a little smaller when calculating if there has been a collision
        robot_x_max = self.robot_x + self.image_data["robot"]["width"]
        robot_y_max = self.robot_y + self.image_data["robot"]["height"]  
        collider_width = self.image_data[shape]["width"]
        collider_height = self.image_data[shape]["height"]
        for index, collider in enumerate(self.object[shape]):
            if ( self.robot_x+dark_edge < collider["x"] < robot_x_max-dark_edge or self.robot_x+dark_edge < collider["x"] + collider_width < robot_x_max-dark_edge ) and \
                   ( self.robot_y+dark_edge < collider["y"] < robot_y_max-dark_edge or self.robot_y+dark_edge < collider["y"] + collider_height < robot_y_max-dark_edge ):
                if shape != "door":
                    self.respawn(shape, index)
                if shape != "coin":
                    self.background_color = (255,0,0)
                return True
        return False

    #shows Game Over screen
    def game_over(self) -> None:
        text = self.game_font.render(f"Coins: {self.coins_collected}", True, (255, 0, 0))
        end_font = pygame.font.SysFont("Arial", 50)
        text_gameover = end_font.render("Game Over", True, (255, 0, 0))
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    exit()
            self.screen.fill((255, 255, 255))
            self.screen.blit(text_gameover, (self.screen_width/2-text_gameover.get_width()/2, self.screen_height/2-text_gameover.get_height()/2))
            self.screen.blit(text, (self.display_points_x, self.display_points_y))
            self.screen.blit(self.image_data["robot"]["picture"], (self.screen_width/2-self.image_data["robot"]["width"]/2, self.screen_height*3/4-self.image_data["robot"]["height"]/2))   

            pygame.display.flip()
            self.clock.tick(60)

MOOC_Jumper()


 
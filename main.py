import pygame
import sys
from random import randint


#initializing setting
def obstacle_movement(obstacle_list):
    if obstacle_list:
        for obstacle_rect, obstacle_type in obstacle_list:
            obstacle_rect.x -= 5
            if obstacle_type == "bomb":
                screen.blit(bomb_surface, obstacle_rect)
            else:
                screen.blit(food_surface, obstacle_rect)

        obstacle_list = [
            obstacle for obstacle in obstacle_list if obstacle[0].right > 0
        ]
        return obstacle_list
    
    else:return[] 

def player_animation():
    global player_surf ,player_index
    if player_rect.bottom<300:
        player_surf=player_jumping
    
    else:
        player_index += 0.1
        if player_index >= len(player_walking):player_index =0
        player_surf=player_walking[int(player_index)]

def collisions(player,obstacles):
    global score
    remaining_obstacles = []
    alive = True
    for obstacle_rect, obstacle_type in obstacles:
        if player.colliderect(obstacle_rect):
            if obstacle_type == "bomb":
                alive = False
            else:
                score += 1
        else:
            remaining_obstacles.append((obstacle_rect, obstacle_type))
    obstacles[:] = remaining_obstacles
    return alive

def score_get():
    global score
    global score_surface
    score_surface = score_font.render(f"Your score is   {score}", False, "black")
    return score

pygame.init()
game_active=True
screen=pygame.display.set_mode((800,400))
pygame.display.set_caption("Luffy's meat run")
clock = pygame.time.Clock()

score =0
#text=on the display
score_font=pygame.font.Font("font/Pixeltype.ttf",50)
end_text=pygame.font.Font("font/Pixeltype.ttf",50)
end_surface=end_text.render(f"To be continued...",False,("black"))

score_surface=score_font.render(f"Your score is   {score}",False,"black")
sky_surface=pygame.image.load('graphics/Sky.png')


#player
player_walk1=pygame.image.load('graphics/player/walk1.png').convert_alpha()
player_walk2=pygame.image.load('graphics/player/walk2.png').convert_alpha()
player_walk3=pygame.image.load('graphics/player/walk3.png').convert_alpha()
player_walk4=pygame.image.load('graphics/player/walk4.png').convert_alpha()
player_walk5=pygame.image.load('graphics/player/walk5.png').convert_alpha()
player_walking=[player_walk1,player_walk2,player_walk4]
player_index =0
player_jumping=pygame.image.load('graphics/player/jump.png').convert_alpha()
#sounds
jump_sound=pygame.mixer.Sound('audio/jump.mp3')
jump_sound.set_volume(0.5)

player_surf=player_walking[player_index]
player_rect= player_surf.get_rect(bottomleft=(20,300))
player_gravity=0

ground_surface=pygame.image.load('graphics/ground.png').convert_alpha()
ground_rect=ground_surface.get_rect(topleft=(0,300))

bomb_surface=pygame.transform.scale_by(
    pygame.image.load('graphics/bomb.png').convert_alpha(), 0.7
)
food_surface=pygame.transform.scale_by(
    pygame.image.load('graphics/food.png').convert_alpha(), 0.7
)

# Each obstacle is a (rectangle, type) pair.
obstacle_rect_list = []
#timer
obstacle_clock=pygame.USEREVENT +1
pygame.time.set_timer(obstacle_clock,1400)


while True:
    #exiting
    for event in pygame.event.get(): 
        if event.type == pygame.QUIT:
            
            pygame.quit()
            sys.exit()
        if game_active:
            if event.type ==pygame.MOUSEBUTTONDOWN :
                if player_rect.collidepoint(event.pos):
                    player_gravity=-20

            if event.type == pygame.KEYDOWN  and player_rect.bottom ==300:
                if event.key == pygame.K_SPACE :
                    player_gravity=-20
                    jump_sound.play()
        else:
            if event.type ==pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game_active=True
                score = 0
                obstacle_rect_list.clear()
                player_rect.bottom = 300
        if event.type == obstacle_clock and game_active==True:
            if randint(0, 1):
                obstacle_rect_list.append(
                    (bomb_surface.get_rect(bottomright=(randint(900, 1100), 300)), "bomb")
                )
            else:
                obstacle_rect_list.append(
                    (food_surface.get_rect(bottomright=(randint(900, 1100), 200)), "food")
                )
    score_get()
    if game_active:
    #blit

        screen.blit(sky_surface,(0,0))
        screen.blit(ground_surface,ground_rect)
        

        screen.blit(score_surface,(260,20))
        
        
        #obstile spwaning
        obstacle_rect_list = obstacle_movement(obstacle_rect_list)

        #player
        player_gravity+=0.85
        player_rect.y +=player_gravity
        if player_rect.bottom >= 300:player_rect.bottom =300
        player_animation()
        screen.blit(player_surf,player_rect)

        #collision
        game_active=collisions(player_rect,obstacle_rect_list)
        
    else:
        screen.fill('red')
        screen.blit(end_surface,(150,170))
        obstacle_rect_list.clear()
        player_rect.y = 300
                

    #Updating 
    pygame.display.update()
    clock.tick(60)
    
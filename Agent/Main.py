import pygame
import sys
import os
import time
import math

from Atomas import Atomas
from Agent import Rollout as agent

pygame.init()

game= Atomas()
agent= agent(depth=2, width=10000)
DELAY= 0

WIDTH, HEIGHT = 500, 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Atomas")

clock= pygame.time.Clock()

def load_atom_data(filepath="res/AtomData.txt"):
    atom_data= {}
    with open(filepath, "r") as file:
        for line in file:
            value, symbol, name, color= line.strip().split()
            atom_data[int(value)]= {"symbol": symbol, "name": name, "color": tuple(int(color[i:i+2], 16) for i in (1, 3, 5))}
    return atom_data

filepath= os.path.join(os.path.dirname(__file__), "res", "AtomData.txt")
atom_data= load_atom_data(filepath)

def draw_atom(surface, value, x, y, radius):
    atom= atom_data[value]

    color = atom["color"]
    symbol = atom["symbol"]

    pygame.draw.circle(surface, color, (x,y), radius)

    font = pygame.font.SysFont("monospace", 20, bold=True)
    text= font.render(symbol, True, (255, 255, 255))
    text_rect= text.get_rect(center=(x,y))
    surface.blit(text, text_rect)

    if value >= 1:
        value_font = pygame.font.SysFont("monospace", 11, bold=True)
        value_text = value_font.render(str(value), True, (255, 255, 255))
        value_rect = value_text.get_rect(center=(x, y+15))
        surface.blit(value_text, value_rect)

def draw_info(surface, score, board, center):
    origin_y= HEIGHT // 2 + 40
    o_radius= WIDTH // 3

    highest_atom= max([center] + board)

    score_font = pygame.font.SysFont("monospace", 48, bold=True)
    score_text = score_font.render(str(score), True, (255, 255, 255))
    score_rect = score_text.get_rect(
        center=(WIDTH // 2, origin_y - o_radius - 110)
    )
    surface.blit(score_text, score_rect)

    if highest_atom >= 1:
        name = atom_data[highest_atom]["name"]
        name_font = pygame.font.SysFont("monospace", 25, bold=True)
        name_text = name_font.render(name, True, (255, 255, 255))
        name_rect = name_text.get_rect(
            center=(WIDTH // 2, origin_y - o_radius - 70)
        )
        surface.blit(name_text, name_rect)

def draw_board(surface, board, center):
    e_radius= WIDTH // 20
    o_radius= WIDTH // 3

    origin_x= WIDTH // 2
    origin_y= HEIGHT // 2 + 60

    atom_count = len(board)

    if atom_count == 0:
        return

    dist = (2 * math.pi) / atom_count

    for i, value in enumerate(board):
        angle = -math.pi / 2 + (i * dist)

        x= origin_x + math.cos(angle) * o_radius
        y= origin_y + math.sin(angle) * o_radius

        draw_atom(surface, value, x, y, e_radius)

    draw_info(surface, game.score, board, center)

    draw_atom(surface, center, origin_x, origin_y, e_radius)

def main():
    running= True
    status= True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running= False

        screen.fill((74, 41, 44))

        draw_board(screen, game.board, game.center)
        if status:
            start_time= time.perf_counter()
            move= agent.get_move(game)
            status= game.act(move[0])
            elapsed= time.perf_counter() - start_time
            print(game)
            time.sleep(max(0, DELAY - elapsed))
        else:
            print(f"Game Over: {game.score}")
            running= False

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
# astar_visual_for_submission.py
# Requires: pip install pygame

import pygame
import heapq
import sys

# ----- Config -----
WIDTH = 700                # window width and height
ROWS = 35                  # grid size (ROWS x ROWS)
TILE = WIDTH // ROWS
FPS = 60

# Colors (close to your video)
BG = (12, 12, 12)          # dark background
WALL = (230, 230, 230)     # white-ish thin walls
VISITED = (60, 120, 140)   # exploration color (muted)
FRONTIER = (80, 180, 160)  # when newly discovered
PATH_COLOR = (0, 170, 230) # cyan/blue final path
START_COLOR = (200, 60, 60) # start (red-ish)
GOAL_COLOR = (0, 200, 120)  # goal (green-ish)
TEXT_COLOR = (240, 240, 240)

pygame.init()
win = pygame.display.set_mode((WIDTH, WIDTH + 40))  # extra 40 px for title/label
pygame.display.set_caption("A* Maze Solver - Visual (for submission)")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)

# ----- Maze creation helper -----
def make_demo_maze(rows):
    # 0 free, 1 wall
    m = [[0]*rows for _ in range(rows)]
    # create lots of thin walls for look similar to screenshot
    for r in range(rows):
        for c in range(rows):
            # sample pattern: vertical and horizontal thin walls with gaps
            if (r % 4 == 0 and c % 2 == 0 and c > 2 and c < rows-3):
                m[r][c] = 1
            if (c % 6 == 0 and r % 2 == 0 and r > 3 and r < rows-4):
                m[r][c] = 1
    # Add some solid blocks for variety
    for i in range(6, 12):
        m[10][i] = 1
    for i in range(14, 20):
        m[i][18] = 1
    # carve a guaranteed path area start bottom-right region blocked? keep open around start/goal later
    return m

# ----- Heuristic -----
def manhattan(a,b):
    return abs(a[0]-b[0]) + abs(a[1]-b[1])

# ----- Drawing functions -----
def draw_maze(surface, maze, start, goal):
    surface.fill(BG)
    # draw thin "wall lines" by drawing small rectangles at wall cells
    for r in range(ROWS):
        for c in range(ROWS):
            if maze[r][c] == 1:
                rect = pygame.Rect(c*TILE, r*TILE + 40, TILE, TILE)
                # draw as a thin line in center: draw smaller rect to appear like lines
                inner = rect.inflate(-TILE//3, -TILE//3)
                pygame.draw.rect(surface, WALL, inner)
    # draw start & goal placeholders (will be overwritten while search)
    sr, sc = start
    gr, gc = goal
    pygame.draw.rect(surface, START_COLOR, (sc*TILE, sr*TILE + 40, TILE, TILE))
    pygame.draw.rect(surface, GOAL_COLOR, (gc*TILE, gr*TILE + 40, TILE, TILE))

def draw_label(surface, length):
    # Draw top label area
    pygame.draw.rect(surface, BG, (0,0, WIDTH, 40))
    label = f"A* Search Length: {length if length is not None else '--'}"
    text = font.render(label, True, TEXT_COLOR)
    surface.blit(text, (10, 10))

# ----- A* with visualization -----
def astar_visual(surface, maze, start, goal):
    open_heap = []
    heapq.heappush(open_heap, (0, start))
    came_from = {}
    gscore = {start: 0}
    visited = set()
    frontier_set = {start}
    directions = [(1,0),(-1,0),(0,1),(0,-1)]

    while open_heap:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

        f, current = heapq.heappop(open_heap)
        if current in visited:
            continue
        frontier_set.discard(current)
        visited.add(current)

        # draw visited node
        r,c = current
        pygame.draw.rect(surface, VISITED, (c*TILE, r*TILE + 40, TILE, TILE))
        # redraw grid walls overlay slightly for style (optional)
        # draw start & goal again
        sr, sc = start
        gr, gc = goal
        pygame.draw.rect(surface, START_COLOR, (sc*TILE, sr*TILE + 40, TILE, TILE))
        pygame.draw.rect(surface, GOAL_COLOR, (gc*TILE, gr*TILE + 40, TILE, TILE))

        # update label (unknown length until goal reached)
        draw_label(surface, None)
        pygame.display.update()
        clock.tick(FPS)

        if current == goal:
            # reconstruct path
            path = []
            node = current
            while node in came_from:
                path.append(node)
                node = came_from[node]
            path.append(start)
            path.reverse()

            # draw final path with thicker blocks and save image
            for (pr, pc) in path:
                pygame.draw.rect(surface, PATH_COLOR, (pc*TILE, pr*TILE + 40, TILE, TILE))
                pygame.display.update()
                pygame.time.delay(25)
            draw_label(surface, len(path))
            pygame.display.update()
            # save final image for submission
            pygame.image.save(surface, "final_path.png")
            return path

        # explore neighbors
        for dr,dc in directions:
            nr, nc = current[0]+dr, current[1]+dc
            neighbor = (nr,nc)
            if 0 <= nr < ROWS and 0 <= nc < ROWS and maze[nr][nc] == 0:
                tentative_g = gscore[current] + 1
                if neighbor not in gscore or tentative_g < gscore[neighbor]:
                    gscore[neighbor] = tentative_g
                    fscore = tentative_g + manhattan(neighbor, goal)
                    heapq.heappush(open_heap, (fscore, neighbor))
                    came_from[neighbor] = current
                    # draw frontier (newly discovered)
                    if neighbor not in visited:
                        pygame.draw.rect(surface, FRONTIER, (nc*TILE, nr*TILE + 40, TILE, TILE))
                        pygame.display.update()
                        frontier_set.add(neighbor)

    # no path
    draw_label(surface, None)
    pygame.display.update()
    pygame.image.save(surface, "final_path.png")
    return None

# ----- MAIN -----
def main():
    maze = make_demo_maze(ROWS)

    # Define start and goal (you can change)
    start = (2, 2)
    goal = (ROWS-3, ROWS-4)

    # ensure start & goal are free
    maze[start[0]][start[1]] = 0
    maze[goal[0]][goal[1]] = 0

    # initial draw
    draw_maze(win, maze, start, goal)
    draw_label(win, None)
    pygame.display.update()

    # small delay so screenshot/video header looks nice
    pygame.time.delay(400)

    found_path = astar_visual(win, maze, start, goal)

    # after completion keep window open until user closes
    finished = True
    while finished:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                finished = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    pygame.image.save(win, "final_path.png")  # save again on 's'
                    print("Saved final_path.png")
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
import pygame
import sys

pygame.init()


BOARD_SIZE = 10
CELL_SIZE = 50
MARGIN = 50

WIDTH = MARGIN * 2 + CELL_SIZE * BOARD_SIZE
HEIGHT = WIDTH + 80

WHITE = (255,255,255)
BLACK = (0,0,0)
WOOD = (222,184,135)
RED = (200,50,50)
GRAY = (230,230,230)
BLUE = (50,50,200)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Caro Game")

font = pygame.font.SysFont("arial",26)
big_font = pygame.font.SysFont("arial",46)


board = [["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

game_mode = None      # None / PVP / AI
current_player = "X"

game_over = False
show_popup = False
winner = None

ai_thinking = False
ai_move_time = 0
AI_DELAY = 500


def draw_menu():

    screen.fill(WOOD)

    title = big_font.render("CARO GAME",True,BLACK)
    screen.blit(title,(WIDTH//2-140,120))

    pvp_button = pygame.Rect(WIDTH//2-150,300,300,60)
    ai_button = pygame.Rect(WIDTH//2-150,400,300,60)

    pygame.draw.rect(screen,BLACK,pvp_button,border_radius=10)
    pygame.draw.rect(screen,BLACK,ai_button,border_radius=10)

    pvp_text = font.render("Player vs Player",True,WHITE)
    ai_text = font.render("Player vs AI",True,WHITE)

    screen.blit(pvp_text,pvp_text.get_rect(center=pvp_button.center))
    screen.blit(ai_text,ai_text.get_rect(center=ai_button.center))

    return pvp_button,ai_button


def draw_board():

    screen.fill(WOOD)

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):

            rect = pygame.Rect(
                MARGIN + col*CELL_SIZE,
                MARGIN + row*CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )

            pygame.draw.rect(screen,BLACK,rect,2)


def draw_pieces():

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):

            x = MARGIN + c*CELL_SIZE + CELL_SIZE//2
            y = MARGIN + r*CELL_SIZE + CELL_SIZE//2

            if board[r][c] == "X":

                pygame.draw.line(screen,RED,
                    (x-18,y-18),(x+18,y+18),3)

                pygame.draw.line(screen,RED,
                    (x-18,y+18),(x+18,y-18),3)

            elif board[r][c] == "O":

                pygame.draw.circle(screen,BLACK,(x,y),20,3)


def draw_ui():

    if not game_over:

        if game_mode == "AI":

            if ai_thinking:
                text = "AI đang suy nghĩ..."
            else:
                text = "Bạn: X | AI: O"

        else:

            text = f"Lượt: {current_player}"

    else:
        text = "Game Over"

    ui = font.render(text,True,BLACK)
    screen.blit(ui,(WIDTH//2-120,HEIGHT-50))


def draw_popup():

    popup = pygame.Rect(WIDTH//2-200,HEIGHT//2-120,400,240)

    pygame.draw.rect(screen,GRAY,popup,border_radius=12)
    pygame.draw.rect(screen,BLACK,popup,3,border_radius=12)

    text = big_font.render(f"{winner} WIN!",True,RED)
    screen.blit(text,text.get_rect(center=(popup.centerx,popup.y+70)))

    play_btn = pygame.Rect(0,0,200,50)
    play_btn.center = (popup.centerx,popup.y+150)

    pygame.draw.rect(screen,BLACK,play_btn,border_radius=8)

    play_text = font.render("Play Again",True,WHITE)
    screen.blit(play_text,play_text.get_rect(center=play_btn.center))

    return play_btn



def check_winner(player):

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):

            if board[r][c] != player:
                continue

            def count(dx,dy):

                i,j = r+dx,c+dy
                cnt = 0

                while 0<=i<BOARD_SIZE and 0<=j<BOARD_SIZE and board[i][j]==player:
                    cnt+=1
                    i+=dx
                    j+=dy

                return cnt

            if (
                count(1,0)>=4 or
                count(0,1)>=4 or
                count(1,1)>=4 or
                count(1,-1)>=4
            ):
                return True

    return False


def evaluate():
    return score("O") - score("X")


def score(player):

    score = 0
    dirs = [(1,0),(0,1),(1,1),(1,-1)]

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):

            if board[r][c] != player:
                continue

            for dx,dy in dirs:

                count = 0
                block = 0

                i,j = r-dx,c-dy
                if 0<=i<BOARD_SIZE and 0<=j<BOARD_SIZE and board[i][j]!="":
                    block+=1

                i,j = r,c

                while 0<=i<BOARD_SIZE and 0<=j<BOARD_SIZE and board[i][j]==player:
                    count+=1
                    i+=dx
                    j+=dy

                if not(0<=i<BOARD_SIZE and 0<=j<BOARD_SIZE) or board[i][j]!="":
                    block+=1

                if count>=5:
                    score+=100000
                elif count==4:
                    score+=10000 if block==0 else 2000
                elif count==3:
                    score+=500 if block==0 else 100
                elif count==2 and block==0:
                    score+=50

    return score


def get_moves():

    moves=set()

    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):

            if board[r][c]!="":

                for dr in range(-1,2):
                    for dc in range(-1,2):

                        nr=r+dr
                        nc=c+dc

                        if 0<=nr<BOARD_SIZE and 0<=nc<BOARD_SIZE:

                            if board[nr][nc]=="":
                                moves.add((nr,nc))

    if not moves:
        return [(BOARD_SIZE//2,BOARD_SIZE//2)]

    scored=[]

    for r,c in moves:

        board[r][c]="O"
        s=evaluate()
        board[r][c]=""

        board[r][c]="X"
        s-=evaluate()
        board[r][c]=""

        scored.append(((r,c),s))

    scored.sort(key=lambda x:x[1],reverse=True)

    scored=scored[:12]

    return [m for m,_ in scored]


def minimax(depth,alpha,beta,maximizing):

    if check_winner("O"):
        return 100000

    if check_winner("X"):
        return -100000

    if depth==0:
        return evaluate()

    if maximizing:

        max_eval=-float("inf")

        for r,c in get_moves():

            board[r][c]="O"

            val=minimax(depth-1,alpha,beta,False)

            board[r][c]=""

            max_eval=max(max_eval,val)
            alpha=max(alpha,val)

            if beta<=alpha:
                break

        return max_eval

    else:

        min_eval=float("inf")

        for r,c in get_moves():

            board[r][c]="X"

            val=minimax(depth-1,alpha,beta,True)

            board[r][c]=""

            min_eval=min(min_eval,val)
            beta=min(beta,val)

            if beta<=alpha:
                break

        return min_eval


def best_move():

    best=-float("inf")
    move=None

    filled=sum(row.count("X")+row.count("O") for row in board)

    if filled<4:
        depth=2
    elif filled<10:
        depth=3
    elif filled<18:
        depth=4
    else:
        depth=5

    for r,c in get_moves():

        board[r][c]="O"

        val=minimax(depth,-float("inf"),float("inf"),False)

        board[r][c]=""

        if val>best:
            best=val
            move=(r,c)

    return move


def is_full():

    for row in board:
        if "" in row:
            return False

    return True


def reset():
    global board, game_over, show_popup, winner, current_player, ai_thinking, game_mode

    board = [["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    game_over = False
    show_popup = False
    winner = None
    current_player = "X"
    ai_thinking = False

    game_mode = None   

running=True

while running:

    if game_mode is None:

        pvp,ai = draw_menu()

        for event in pygame.event.get():

            if event.type==pygame.QUIT:
                running=False

            if event.type==pygame.MOUSEBUTTONDOWN:

                mx,my=pygame.mouse.get_pos()

                if pvp.collidepoint(mx,my):
                    game_mode="PVP"

                if ai.collidepoint(mx,my):
                    game_mode="AI"

        pygame.display.flip()
        continue


    draw_board()
    draw_pieces()
    draw_ui()

    play=None

    if show_popup:
        play=draw_popup()

    for event in pygame.event.get():

        if event.type==pygame.QUIT:
            running=False

        if event.type==pygame.MOUSEBUTTONDOWN:

            mx,my=pygame.mouse.get_pos()

            if show_popup:

                if play and play.collidepoint(mx,my):
                    reset()

            elif not game_over and not ai_thinking:

                col=(mx-MARGIN)//CELL_SIZE
                row=(my-MARGIN)//CELL_SIZE

                if 0<=row<BOARD_SIZE and 0<=col<BOARD_SIZE:

                    if board[row][col]=="":

                        board[row][col]=current_player

                        if check_winner(current_player):

                            winner=current_player
                            game_over=True
                            show_popup=True

                        elif is_full():

                            winner="HÒA"
                            game_over=True
                            show_popup=True

                        else:

                            if game_mode=="PVP":
                                current_player="O" if current_player=="X" else "X"

                            else:

                                ai_thinking=True
                                ai_move_time=pygame.time.get_ticks()

    if game_mode=="AI" and ai_thinking and not game_over:

        if pygame.time.get_ticks()-ai_move_time>AI_DELAY:

            move=best_move()

            if move:

                board[move[0]][move[1]]="O"

                if check_winner("O"):

                    winner="O"
                    game_over=True
                    show_popup=True

            ai_thinking=False


    pygame.display.flip()

pygame.quit()
sys.exit()
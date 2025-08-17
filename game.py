import OpenGL.GL as GL
import OpenGL.GLUT as GLUT
import OpenGL.GLU as GLU
import math
import numpy as np
from enum import Enum


WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
GRID_LENGTH = 4


camera_pos = (0.0, -12.0, 10.0)
camera_center = (0.0, 0.0, 0.0)
camera_up = (0.0, 0.0, 1.0)
zoom_out = 1.0
fovY = 60.0
zNear = 0.1
zFar = 50.0
screen_ratio = WINDOW_WIDTH / WINDOW_HEIGHT


camera_distance_xy = math.sqrt(camera_pos[0]**2 + camera_pos[1]**2)
camera_angle_deg = math.degrees(math.atan2(camera_pos[1], camera_pos[0]))
camera_height = camera_pos[2]


selected_row = 1
selected_col = 1
move_to_row = 1
move_to_col = 1
selected = False
in_game = True
check = False
checkmate = False
close_game = False
need_promote = False
verify = False


class PieceType(Enum):
    PAWN = 0
    ROOK = 1
    KNIGHT = 2
    BISHOP = 3
    QUEEN = 4
    KING = 5

class PieceColor(Enum):
    WHITE = 0
    BLACK = 1

class MoveType(Enum):
    NORMAL = 0
    CAPTURE = 1
    EN_PASSANT = 2
    CASTLING = 3

class Piece:
    def __init__(self, piece_type, color, row, col):
        self.type = piece_type
        self.color = color
        self.row = row
        self.col = col
        self.has_moved = False
    
    def get_type(self):
        return self.type
    
    def get_color(self):
        return self.color
    
    def has_been_moved(self):
        return self.has_moved
    
    def set_moved(self):
        self.has_moved = True

class Board:
    MIN_ROW_INDEX = 1
    MAX_ROW_INDEX = 8
    MIN_COL_INDEX = 1
    MAX_COL_INDEX = 8
    
    def __init__(self):
        self.board = [[None for _ in range(9)] for _ in range(9)]
        self.setup_pieces()
    def setup_pieces(self):
        self.board[1][1] = Piece(PieceType.ROOK, PieceColor.WHITE, 1, 1)
        self.board[2][1] = Piece(PieceType.KNIGHT, PieceColor.WHITE, 2, 1)
        self.board[3][1] = Piece(PieceType.BISHOP, PieceColor.WHITE, 3, 1)
        self.board[4][1] = Piece(PieceType.QUEEN, PieceColor.WHITE, 4, 1)
        self.board[5][1] = Piece(PieceType.KING, PieceColor.WHITE, 5, 1)
        self.board[6][1] = Piece(PieceType.BISHOP, PieceColor.WHITE, 6, 1)
        self.board[7][1] = Piece(PieceType.KNIGHT, PieceColor.WHITE, 7, 1)
        self.board[8][1] = Piece(PieceType.ROOK, PieceColor.WHITE, 8, 1)
        
        for i in range(1, 9):
            self.board[i][2] = Piece(PieceType.PAWN, PieceColor.WHITE, i, 2)
        
        self.board[1][8] = Piece(PieceType.ROOK, PieceColor.BLACK, 1, 8)
        self.board[2][8] = Piece(PieceType.KNIGHT, PieceColor.BLACK, 2, 8)
        self.board[3][8] = Piece(PieceType.BISHOP, PieceColor.BLACK, 3, 8)
        self.board[4][8] = Piece(PieceType.QUEEN, PieceColor.BLACK, 4, 8)
        self.board[5][8] = Piece(PieceType.KING, PieceColor.BLACK, 5, 8)
        self.board[6][8] = Piece(PieceType.BISHOP, PieceColor.BLACK, 6, 8)
        self.board[7][8] = Piece(PieceType.KNIGHT, PieceColor.BLACK, 7, 8)
        self.board[8][8] = Piece(PieceType.ROOK, PieceColor.BLACK, 8, 8)
        
        for i in range(1, 9):
            self.board[i][7] = Piece(PieceType.PAWN, PieceColor.BLACK, i, 7)
    
    def get_piece(self, row, col):
        if self.is_valid_position(row, col):
            return self.board[row][col]
        return None
    
    def is_valid_position(self, row, col):
        return (row >= self.MIN_ROW_INDEX and row <= self.MAX_ROW_INDEX and 
                col >= self.MIN_COL_INDEX and col <= self.MAX_COL_INDEX)
    
    def is_square_occupied(self, row, col):
        return self.get_piece(row, col) is not None
    
    def remove_piece(self, row, col):
        if self.is_valid_position(row, col):
            piece = self.board[row][col]
            self.board[row][col] = None
            return piece
        return None
    
    def place_piece(self, piece, row, col):
        if self.is_valid_position(row, col):
            self.board[row][col] = piece
            if piece:
                piece.row = row
                piece.col = col
                
class Move:
    def __init__(self, start_row, start_col, dest_row, dest_col, move_type=MoveType.NORMAL):
        self.start_row = start_row
        self.start_col = start_col
        self.dest_row = dest_row
        self.dest_col = dest_col
        self.move_type = move_type
    
    def get_source_position(self):
        return (self.start_row, self.start_col)
    
    def get_destination_position(self):
        return (self.dest_row, self.dest_col)
    
    def get_type(self):
        return self.move_type

class Game:
    def __init__(self):
        self.board = Board()
        self.current_turn = PieceColor.WHITE
        self.last_move = None
        self.white_king_row = 5
        self.white_king_col = 1
        self.black_king_row = 5
        self.black_king_col = 8
        self.white_score = 0
        self.black_score = 0

    def get_piece_value(self, piece_type):
        if piece_type == PieceType.PAWN:
            return 1
        elif piece_type == PieceType.KNIGHT:
            return 3
        elif piece_type == PieceType.BISHOP:
            return 3
        elif piece_type == PieceType.ROOK:
            return 5
        elif piece_type == PieceType.QUEEN:
            return 9
        else:
            return 0

    def get_board(self):
        return self.board
    
    def get_turn_color(self):
        return self.current_turn
    
    def next_turn(self):
        self.current_turn = PieceColor.BLACK if self.current_turn == PieceColor.WHITE else PieceColor.WHITE
    
    def get_piece(self, row, col):
        return self.board.get_piece(row, col)
    
    def is_square_occupied(self, row, col):
        return self.board.is_square_occupied(row, col)
    
    def get_piece_color(self, row, col):
        piece = self.get_piece(row, col)
        if piece:
            return piece.get_color()
        return None
    
    def in_check_state(self):
        if self.current_turn == PieceColor.WHITE:
            return self.is_square_under_attack(self.white_king_row, self.white_king_col, PieceColor.BLACK)
        else:
            return self.is_square_under_attack(self.black_king_row, self.black_king_col, PieceColor.WHITE)
    
    def in_check_mate_state(self):
        if not self.in_check_state():
            return False
        
        king_row, king_col = None, None
        if self.current_turn == PieceColor.WHITE:
            king_row, king_col = self.white_king_row, self.white_king_col
        else:
            king_row, king_col = self.black_king_row, self.black_king_col
        
        king_moves = self.get_valid_moves(king_row, king_col)
        for move in king_moves:
            dest_r, dest_c = move.get_destination_position()
            original_piece = self.get_piece(dest_r, dest_c)
            king_piece = self.get_piece(king_row, king_col)
            
            self.board.remove_piece(king_row, king_col)
            self.board.place_piece(king_piece, dest_r, dest_c)
            
            attacking_color = PieceColor.BLACK if self.current_turn == PieceColor.WHITE else PieceColor.WHITE
            still_in_check = self.is_square_under_attack(dest_r, dest_c, attacking_color)
            
            self.board.remove_piece(dest_r, dest_c)
            self.board.place_piece(king_piece, king_row, king_col)
            if original_piece:
                self.board.place_piece(original_piece, dest_r, dest_c)
            
            if not still_in_check:
                return False
        
        return False
        
    def is_square_under_attack(self, row, col, attacking_color):
        for r in range(1, 9):
            for c in range(1, 9):
                piece = self.get_piece(r, c) 
                if piece and piece.get_color() == attacking_color:
                    valid_moves = []
                    
                    if piece.get_type() == PieceType.PAWN:
                        if piece.get_color() == PieceColor.WHITE:
                            if (r-1 == row and c+1 == col) or (r+1 == row and c+1 == col):
                                return True
                        else:
                            if (r-1 == row and c-1 == col) or (r+1 == row and c-1 == col):
                                return True
                                
                    elif piece.get_type() == PieceType.KNIGHT:
                        knight_moves = [
                            (r+2, c+1), (r+2, c-1),
                            (r-2, c+1), (r-2, c-1),
                            (r+1, c+2), (r-1, c+2),
                            (r+1, c-2), (r-1, c-2)
                        ]
                        if (row, col) in knight_moves:
                            return True
                            
                    elif piece.get_type() in [PieceType.ROOK, PieceType.BISHOP, PieceType.QUEEN, PieceType.KING]:
                        dr = 0 if row == r else (1 if row > r else -1)
                        dc = 0 if col == c else (1 if col > c else -1)
                        
                        if (piece.get_type() == PieceType.ROOK and (dr == 0 or dc == 0)) or \
                        (piece.get_type() == PieceType.BISHOP and abs(dr) == abs(dc)) or \
                        (piece.get_type() == PieceType.QUEEN) or \
                        (piece.get_type() == PieceType.KING and abs(r - row) <= 1 and abs(c - col) <= 1):
                            
                            check_r, check_c = r + dr, c + dc
                            path_clear = True
                            
                            while check_r != row or check_c != col:
                                if self.is_square_occupied(check_r, check_c):
                                    path_clear = False
                                    break
                                check_r += dr
                                check_c += dc
                            
                            if path_clear:
                                return True
                                
        return False
        
    def get_valid_moves(self, row, col):
        piece = self.get_piece(row, col)
        if not piece:
            return []
        
        valid_moves = []
        if piece.get_type() == PieceType.PAWN:
            if piece.get_color() == PieceColor.WHITE:
                if not self.is_square_occupied(row, col+1):
                    valid_moves.append(Move(row, col, row, col+1))
                    if col == 2 and not self.is_square_occupied(row, col+2):
                        valid_moves.append(Move(row, col, row, col+2))
                if row > 1 and self.is_square_occupied(row-1, col+1) and self.get_piece_color(row-1, col+1) == PieceColor.BLACK:
                    valid_moves.append(Move(row, col, row-1, col+1, MoveType.CAPTURE))
                if row < 8 and self.is_square_occupied(row+1, col+1) and self.get_piece_color(row+1, col+1) == PieceColor.BLACK:
                    valid_moves.append(Move(row, col, row+1, col+1, MoveType.CAPTURE))
            else:
                if not self.is_square_occupied(row, col-1):
                    valid_moves.append(Move(row, col, row, col-1))
                    if col == 7 and not self.is_square_occupied(row, col-2):
                        valid_moves.append(Move(row, col, row, col-2))
                if row > 1 and self.is_square_occupied(row-1, col-1) and self.get_piece_color(row-1, col-1) == PieceColor.WHITE:
                    valid_moves.append(Move(row, col, row-1, col-1, MoveType.CAPTURE))
                if row < 8 and self.is_square_occupied(row+1, col-1) and self.get_piece_color(row+1, col-1) == PieceColor.WHITE:
                    valid_moves.append(Move(row, col, row+1, col-1, MoveType.CAPTURE))
    
        elif piece.get_type() == PieceType.ROOK:
            directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
            
            for dr, dc in directions:
                r, c = row + dr, col + dc
                while self.board.is_valid_position(r, c):
                    if not self.is_square_occupied(r, c):
                        valid_moves.append(Move(row, col, r, c))
                    elif self.get_piece_color(r, c) != piece.get_color():
                        valid_moves.append(Move(row, col, r, c, MoveType.CAPTURE))
                        break
                    else:
                        break
                    r += dr
                    c += dc
                
        elif piece.get_type() == PieceType.KNIGHT:
            knight_moves = [
                (row+2, col+1), (row+2, col-1),
                (row-2, col+1), (row-2, col-1),
                (row+1, col+2), (row-1, col+2),
                (row+1, col-2), (row-1, col-2)
            ]
            
            for r, c in knight_moves:
                if self.board.is_valid_position(r, c):
                    if not self.is_square_occupied(r, c):
                        valid_moves.append(Move(row, col, r, c))
                    elif self.get_piece_color(r, c) != piece.get_color():
                        valid_moves.append(Move(row, col, r, c, MoveType.CAPTURE))
        
        elif piece.get_type() == PieceType.BISHOP:
            directions = [(1, 1), (-1, 1), (1, -1), (-1, -1)]
            
            for dr, dc in directions:
                r, c = row + dr, col + dc
                while self.board.is_valid_position(r, c):
                    if not self.is_square_occupied(r, c):
                        valid_moves.append(Move(row, col, r, c))
                    elif self.get_piece_color(r, c) != piece.get_color():
                        valid_moves.append(Move(row, col, r, c, MoveType.CAPTURE))
                        break
                    else:
                        break
                    r += dr
                    c += dc
        
        elif piece.get_type() == PieceType.QUEEN:
            directions = [
                (0, 1), (1, 0), (0, -1), (-1, 0),
                (1, 1), (-1, 1), (1, -1), (-1, -1)
            ]
            
            for dr, dc in directions:
                r, c = row + dr, col + dc
                while self.board.is_valid_position(r, c):
                    if not self.is_square_occupied(r, c):
                        valid_moves.append(Move(row, col, r, c))
                    elif self.get_piece_color(r, c) != piece.get_color():
                        valid_moves.append(Move(row, col, r, c, MoveType.CAPTURE))
                        break
                    else:
                        break
                    r += dr
                    c += dc
        
        elif piece.get_type() == PieceType.KING:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    
                    r, c = row + dr, col + dc
                    if self.board.is_valid_position(r, c):
                        if not self.is_square_occupied(r, c):
                            valid_moves.append(Move(row, col, r, c))
                        elif self.get_piece_color(r, c) != piece.get_color():
                            valid_moves.append(Move(row, col, r, c, MoveType.CAPTURE))
            
            
        return valid_moves

    def move(self, start_row, start_col, dest_row, dest_col):
        piece = self.get_piece(start_row, start_col)
        if not piece or piece.get_color() != self.current_turn:
            return False

        valid_moves = self.get_valid_moves(start_row, start_col)
        move_valid = False
        for move in valid_moves:
            if move.get_destination_position() == (dest_row, dest_col):
                move_valid = True
                break

        if not move_valid:
            return False

        captured_piece = self.board.remove_piece(dest_row, dest_col)

        if captured_piece is not None and captured_piece.get_type() is not None:
            value = self.get_piece_value(captured_piece.get_type())
            if self.current_turn == PieceColor.WHITE:
                self.white_score += value
            else:
                self.black_score += value

        moved_piece = self.board.remove_piece(start_row, start_col)
        self.board.place_piece(moved_piece, dest_row, dest_col)
        moved_piece.set_moved()

        if moved_piece.get_type() == PieceType.KING:
            if moved_piece.get_color() == PieceColor.WHITE:
                self.white_king_row = dest_row
                self.white_king_col = dest_col
            else:
                self.black_king_row = dest_row
                self.black_king_col = dest_col

        self.last_move = Move(start_row, start_col, dest_row, dest_col)
        return True

    def promote(self, row, col, new_piece_type):
        piece = self.get_piece(row, col)
        if not piece or piece.get_type() != PieceType.PAWN:
            return False
        if new_piece_type is None:
            return False

        piece = self.get_piece(row, col)
        if not piece or piece.get_type() != PieceType.PAWN:
            return False
        
        if (piece.get_color() == PieceColor.WHITE and col == 8) or \
           (piece.get_color() == PieceColor.BLACK and col == 1):
            new_piece = Piece(new_piece_type, piece.get_color(), row, col)
            self.board.remove_piece(row, col)
            self.board.place_piece(new_piece, row, col)
            return True
        
        return False

chess = None

def draw_text(x, y, text, font=GLUT.GLUT_BITMAP_TIMES_ROMAN_24):
    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glPushMatrix()
    GL.glLoadIdentity()
    GLU.gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)

    GL.glMatrixMode(GL.GL_MODELVIEW)
    GL.glPushMatrix()
    GL.glLoadIdentity()

    GL.glColor3f(1.0, 1.0, 0.0)
    GL.glRasterPos2i(x, y)
    for char in text:
        GLUT.glutBitmapCharacter(font, ord(char))

    GL.glPopMatrix()
    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glPopMatrix()
    GL.glMatrixMode(GL.GL_MODELVIEW)

def draw_chess_board():
    board_half_size = 4.0
    frame_offset = 0.5
    base_offset = 1.0
    top_z = 0.0
    frame_z = -0.1
    base_z = -0.5

    chess_board = [
        [-board_half_size, -board_half_size, top_z], [-board_half_size, board_half_size, top_z],
        [board_half_size, board_half_size, top_z], [board_half_size, -board_half_size, top_z],
        [-(board_half_size + frame_offset), -(board_half_size + frame_offset), frame_z],
        [-(board_half_size + frame_offset), (board_half_size + frame_offset), frame_z],
        [(board_half_size + frame_offset), (board_half_size + frame_offset), frame_z],
        [(board_half_size + frame_offset), -(board_half_size + frame_offset), frame_z],
        [-(board_half_size + base_offset), -(board_half_size + base_offset), base_z],
        [-(board_half_size + base_offset), (board_half_size + base_offset), base_z],
        [(board_half_size + base_offset), (board_half_size + base_offset), base_z],
        [(board_half_size + base_offset), -(board_half_size + base_offset), base_z]
    ]

    GL.glPushMatrix()

    GL.glBegin(GL.GL_QUADS)
    GL.glColor3f(0.6, 0.3, 0.1)
    GL.glVertex3fv(chess_board[8])
    GL.glVertex3fv(chess_board[9])
    GL.glVertex3fv(chess_board[10])
    GL.glVertex3fv(chess_board[11])
    GL.glEnd()

    GL.glBegin(GL.GL_QUADS)
    GL.glColor3f(0.803, 0.522, 0.247)
    GL.glVertex3fv(chess_board[0])
    GL.glVertex3fv(chess_board[1])
    GL.glColor3f(0.545, 0.271, 0.075)
    GL.glVertex3fv(chess_board[5])
    GL.glVertex3fv(chess_board[4])
    GL.glEnd()
    GL.glBegin(GL.GL_QUADS)
    GL.glColor3f(0.803, 0.522, 0.247)
    GL.glVertex3fv(chess_board[1])
    GL.glVertex3fv(chess_board[2])
    GL.glColor3f(0.545, 0.271, 0.075)
    GL.glVertex3fv(chess_board[6])
    GL.glVertex3fv(chess_board[5])
    GL.glEnd()
    GL.glBegin(GL.GL_QUADS)
    GL.glColor3f(0.803, 0.522, 0.247)
    GL.glVertex3fv(chess_board[2])
    GL.glVertex3fv(chess_board[3])
    GL.glColor3f(0.545, 0.271, 0.075)
    GL.glVertex3fv(chess_board[7])
    GL.glVertex3fv(chess_board[6])
    GL.glEnd()
    GL.glBegin(GL.GL_QUADS)
    GL.glColor3f(0.803, 0.522, 0.247)
    GL.glVertex3fv(chess_board[3])
    GL.glVertex3fv(chess_board[0])
    GL.glColor3f(0.545, 0.271, 0.075)
    GL.glVertex3fv(chess_board[4])
    GL.glVertex3fv(chess_board[7])
    GL.glEnd()


    GL.glPopMatrix()
    GL.glColor3f(0, 0, 0)

def draw_board_squares():
    global selected_row, selected_col, selected, chess
    square_size = 1.0
    board_origin_x = -4.0
    board_origin_y = -4.0
    square_z = 0.01

    for row in range(1, 9):
        for col in range(1, 9):
            x = board_origin_x + (row - 1) * square_size
            y = board_origin_y + (col - 1) * square_size

            if row == selected_row and col == selected_col:
                if selected:
                    GL.glColor3f(0.33, 0.42, 0.184)
                elif chess and chess.is_square_occupied(selected_row, selected_col):
                    if chess.get_piece_color(selected_row, selected_col) == chess.get_turn_color():
                        GL.glColor3f(0.0, 0.5, 0.0)
                    else:
                        GL.glColor3f(1.0, 0.0, 0.0)
                else:
                    GL.glColor3f(0.3, 0.7, 0.5)
            elif (row + col) % 2 == 1:
                GL.glColor3f(0.949, 0.894, 0.788)
            else:
                GL.glColor3f(0.243, 0.176, 0.141)

            GL.glPushMatrix()
            GL.glTranslatef(x, y, square_z)
            GL.glBegin(GL.GL_QUADS)
            GL.glVertex3f(0.0, 0.0, 0.0)
            GL.glVertex3f(square_size, 0.0, 0.0)
            GL.glVertex3f(square_size, square_size, 0.0)
            GL.glVertex3f(0.0, square_size, 0.0)
            GL.glEnd()
            GL.glPopMatrix()

    GL.glColor3f(0, 0, 0)

def draw_move_to_square():
    global move_to_row, move_to_col, selected
    square_size = 1.0
    board_origin_x = -4.0
    board_origin_y = -4.0
    highlight_z = 0.015

    if selected:
        x = board_origin_x + (move_to_row - 1) * square_size
        y = board_origin_y + (move_to_col - 1) * square_size

        GL.glPushMatrix()
        GL.glColor3f(0.5, 1.0, 0.0)
        GL.glTranslatef(x, y, highlight_z)
        GL.glScalef(0.98, 0.98, 1.0)
        GL.glBegin(GL.GL_QUADS)
        GL.glVertex3f(0.0, 0.0, 0.0)
        GL.glVertex3f(square_size, 0.0, 0.0)
        GL.glVertex3f(square_size, square_size, 0.0)
        GL.glVertex3f(0.0, square_size, 0.0)
        GL.glEnd()
        GL.glPopMatrix()

    GL.glColor3f(0, 0, 0)

def draw_valid_moves():
    global selected, selected_row, selected_col, chess
    square_size = 1.0
    board_origin_x = -4.0
    board_origin_y = -4.0
    highlight_z = 0.012

    if selected and chess:
        valid_moves = chess.get_valid_moves(selected_row, selected_col)

        for move in valid_moves:
            row, col = move.get_destination_position()

            if move.get_type() == MoveType.NORMAL:
                GL.glColor3f(0.0, 0.7, 0.0)
            elif move.get_type() == MoveType.CAPTURE:
                GL.glColor3f(0.9, 0.2, 0.0)
            elif move.get_type() == MoveType.EN_PASSANT:
                 GL.glColor3f(0.0, 0.7, 0.0)
            elif move.get_type() == MoveType.CASTLING:
                GL.glColor3f(0.196, 0.804, 0.196)

            x = board_origin_x + (row - 1) * square_size
            y = board_origin_y + (col - 1) * square_size

            GL.glPushMatrix()
            GL.glTranslatef(x, y, highlight_z)
            GL.glScalef(0.99, 0.99, 1.0)
            GL.glBegin(GL.GL_QUADS)
            GL.glVertex3f(0.0, 0.0, 0.0)
            GL.glVertex3f(square_size, 0.0, 0.0)
            GL.glVertex3f(square_size, square_size, 0.0)
            GL.glVertex3f(0.0, square_size, 0.0)
            GL.glEnd()
            GL.glPopMatrix()

    GL.glColor3f(0, 0, 0)

def _draw_pawn():
    quad = GLU.gluNewQuadric()
    GLU.gluCylinder(quad, 0.25, 0.0, 0.6, 10, 5)
    GLU.gluDeleteQuadric(quad)

def _draw_rook():
    quad = GLU.gluNewQuadric()
    base_height = 0.5
    top_height = 0.2
    base_radius = 0.3
    top_radius = 0.35

    GLU.gluCylinder(quad, base_radius, base_radius, base_height, 12, 5)
    GLU.gluDisk(quad, 0, base_radius, 12, 1)

    GL.glTranslatef(0, 0, base_height)
    GLU.gluDisk(quad, 0, top_radius, 12, 1)
    GLU.gluCylinder(quad, top_radius, top_radius, top_height, 12, 1)
    GL.glTranslatef(0, 0, top_height)
    GLU.gluDisk(quad, 0, top_radius, 12, 1)
    GLU.gluDeleteQuadric(quad)

def _draw_knight():
    GL.glPushMatrix()
    GL.glScalef(0.5, 0.5, 0.4)
    GLUT.glutSolidCube(1.0)
    GL.glPopMatrix()
    GL.glPushMatrix()
    GL.glTranslatef(0.1, 0, 0.35)
    GL.glRotatef(20, 0, 1, 0)
    GL.glScalef(0.3, 0.3, 0.5)
    GLUT.glutSolidCube(1.0)
    GL.glPopMatrix()

def _draw_bishop():
    quad = GLU.gluNewQuadric()
    height = 0.8
    radius = 0.25
    sphere_radius = 0.1

    GLU.gluCylinder(quad, radius, radius * 0.5, height, 10, 5)
    GLU.gluDisk(quad, 0, radius, 10, 1)
    GL.glTranslatef(0, 0, height)
    GLUT.glutSolidSphere(sphere_radius, 8, 8)
    GLU.gluDeleteQuadric(quad)

def _draw_queen():
    quad = GLU.gluNewQuadric()
    base_height = 0.6
    radius = 0.3
    sphere_radius = 0.35

    GLU.gluCylinder(quad, radius, radius, base_height, 12, 5)
    GLU.gluDisk(quad, 0, radius, 12, 1)
    GL.glTranslatef(0, 0, base_height)
    GLUT.glutSolidSphere(sphere_radius, 12, 12)
    GLU.gluDeleteQuadric(quad)

def _draw_king():
    quad = GLU.gluNewQuadric()
    base_height = 0.8
    radius = 0.3
    cross_size = 0.15

    GLU.gluCylinder(quad, radius, radius, base_height, 12, 5)
    GLU.gluDisk(quad, 0, radius, 12, 1)

    GL.glPushMatrix()
    GL.glTranslatef(0, 0, base_height + cross_size * 0.5)

    GL.glPushMatrix()
    GL.glScalef(0.1, 0.1, cross_size * 1.5)
    GLUT.glutSolidCube(1.0)
    GL.glPopMatrix()
    GL.glPushMatrix()
    GL.glScalef(cross_size * 1.5, 0.1, 0.1)
    GLUT.glutSolidCube(1.0)
    GL.glPopMatrix()
    GL.glPopMatrix()

    GLU.gluDeleteQuadric(quad)


def draw_chess_pieces():
    global chess, selected, selected_row, selected_col
    square_size = 1.0
    board_origin_x = -4.0
    board_origin_y = -4.0
    piece_base_z = 0.02

    if not chess:
        return

    for row in range(1, 9):
        for col in range(1, 9):
            if chess.is_square_occupied(row, col):
                piece = chess.get_piece(row, col)

                height_z = piece_base_z + 0.5 if selected and row == selected_row and col == selected_col else piece_base_z

                center_x = board_origin_x + (row - 1 + 0.5) * square_size
                center_y = board_origin_y + (col - 1 + 0.5) * square_size

                GL.glPushMatrix()
                GL.glTranslatef(center_x, center_y, height_z)
                GL.glScalef(0.8, 0.8, 0.8)

                if piece.get_color() == PieceColor.WHITE:
                    GL.glColor3f(0.639, 0.455, 0.255)
                else:
                    GL.glColor3f(0.1, 0.1, 0.1)

                if piece.get_type() == PieceType.PAWN:
                    _draw_pawn()
                elif piece.get_type() == PieceType.ROOK:
                    _draw_rook()
                elif piece.get_type() == PieceType.KNIGHT:
                    _draw_knight()
                elif piece.get_type() == PieceType.BISHOP:
                    _draw_bishop()
                elif piece.get_type() == PieceType.QUEEN:
                    _draw_queen()
                elif piece.get_type() == PieceType.KING:
                    _draw_king()

                GL.glPopMatrix()

def key_function(key, x, y):
    global selected_row, selected_col, move_to_row, move_to_col, selected, chess
    global in_game, verify, check, checkmate, close_game, need_promote

    key = key.decode('utf-8') if isinstance(key, bytes) else key


    if key in ['w', 'W']:
        if not need_promote and not checkmate and not verify and in_game:
            if not selected and selected_col < 8:
                selected_col += 1
            if selected and move_to_col < 8:
                move_to_col += 1

    elif key in ['s', 'S']:
         if not need_promote and not checkmate and not verify and in_game:
            if not selected and selected_col > 1:
                selected_col -= 1
            if selected and move_to_col > 1:
                move_to_col -= 1

    elif key in ['a', 'A']:
         if not need_promote and not checkmate and not verify and in_game:
            if not selected and selected_row > 1:
                selected_row -= 1
            if selected and move_to_row > 1:
                move_to_row -= 1

    elif key in ['d', 'D']:
         if not need_promote and not checkmate and not verify and in_game:
            if not selected and selected_row < 8:
                selected_row += 1
            if selected and move_to_row < 8:
                move_to_row += 1

    elif key in [' ', '\r']:
        if in_game and not need_promote and not checkmate and not verify:
            if not selected:
                if chess.is_square_occupied(selected_row, selected_col):
                    piece = chess.get_piece(selected_row, selected_col)
                    if piece.get_color() == chess.get_turn_color():
                        selected = True
                        move_to_row = selected_row
                        move_to_col = selected_col
            else:
                piece = chess.get_piece(selected_row, selected_col)
                moved = chess.move(selected_row, selected_col, move_to_row, move_to_col)

                if moved:
                    if piece.get_type() == PieceType.PAWN:
                        if (piece.get_color() == PieceColor.WHITE and move_to_col == 8) or \
                           (piece.get_color() == PieceColor.BLACK and move_to_col == 1):
                            need_promote = True
                            selected_row = move_to_row
                            selected_col = move_to_col
                            selected = False
                        else:
                             selected = False

                    else:
                         selected = False

                    if not need_promote:
                        chess.next_turn()
                        check = chess.in_check_state()
                        checkmate = chess.in_check_mate_state()
                        selected_row = move_to_row
                        selected_col = move_to_col

                else:
                    selected = False
                    move_to_row = selected_row
                    move_to_col = selected_col


    elif key in ['q', 'Q']:
        if need_promote:
            if chess.promote(selected_row, selected_col, PieceType.QUEEN):
                need_promote = False
                chess.next_turn()
                check = chess.in_check_state()
                checkmate = chess.in_check_mate_state()

    elif key in ['r', 'R']:
        if need_promote:
             if chess.promote(selected_row, selected_col, PieceType.ROOK):
                need_promote = False
                chess.next_turn()
                check = chess.in_check_state()
                checkmate = chess.in_check_mate_state()

    elif key in ['n', 'N']:
        if need_promote:
             if chess.promote(selected_row, selected_col, PieceType.KNIGHT):
                need_promote = False
                chess.next_turn()
                check = chess.in_check_state()
                checkmate = chess.in_check_mate_state()

    elif key in ['b', 'B']:
        if need_promote:
            if chess.promote(selected_row, selected_col, PieceType.BISHOP):
                need_promote = False
                chess.next_turn()
                check = chess.in_check_state()
                checkmate = chess.in_check_mate_state()

    elif key == '\x1b':
        if selected:
            selected = False
            move_to_row = selected_row
            move_to_col = selected_col
        elif need_promote or checkmate or verify:
            need_promote = False
            verify = False
        elif in_game and not checkmate:
            verify = True
        elif checkmate:
             pass
        else:
            close_game = True

    elif key in ['y', 'Y']:
        if verify:
            in_game = False
            verify = False
            selected = False
            check = False
            checkmate = False
            need_promote = False


    elif key in ['g', 'G']:
        if not in_game or checkmate:
            selected_row = 4
            selected_col = 4
            move_to_row = 4
            move_to_col = 4
            selected = False
            chess = Game()
            in_game = True
            check = False
            checkmate = False
            verify = False
            need_promote = False

    GLUT.glutPostRedisplay()

def special_key_function(key, x, y):
    global camera_pos, camera_angle_deg, camera_distance_xy, camera_height
    angle_step = 5.0
    height_step = 1.0

    if key == GLUT.GLUT_KEY_UP:
        camera_height += height_step

    elif key == GLUT.GLUT_KEY_DOWN:
        camera_height -= height_step

    elif key == GLUT.GLUT_KEY_LEFT:
        camera_angle_deg -= angle_step

    elif key == GLUT.GLUT_KEY_RIGHT:
        camera_angle_deg += angle_step


    angle_rad = math.radians(camera_angle_deg)
    cx = camera_distance_xy * math.cos(angle_rad)
    cy = camera_distance_xy * math.sin(angle_rad)
    cz = camera_height

    camera_pos = (cx, cy, cz)

    GLUT.glutPostRedisplay()

def mouse_function(button, state, x, y):
    global selected_row, selected_col, move_to_row, move_to_col, selected, chess
    global in_game, verify, check, checkmate, close_game, need_promote
    square_size = 1.0
    board_origin_x = -4.0
    board_origin_y = -4.0

    if button == GLUT.GLUT_LEFT_BUTTON and state == GLUT.GLUT_DOWN:
        viewport = GL.glGetIntegerv(GL.GL_VIEWPORT)
        modelview = GL.glGetDoublev(GL.GL_MODELVIEW_MATRIX)
        projection = GL.glGetDoublev(GL.GL_PROJECTION_MATRIX)

        winX = float(x)
        winY = float(viewport[3] - y)

        depth = GL.glReadPixels(int(winX), int(winY), 1, 1, GL.GL_DEPTH_COMPONENT, GL.GL_FLOAT)

        objX, objY, objZ = GLU.gluUnProject(winX, winY, depth, modelview, projection)

        clicked_row = int((objX - board_origin_x) / square_size) + 1
        clicked_col = int((objY - board_origin_y) / square_size) + 1

        print(f"Mouse click: ({x},{y}) -> Win: ({winX},{winY}) Depth: {depth} -> Obj: ({objX:.2f}, {objY:.2f}, {objZ:.2f}) -> Board: ({clicked_row},{clicked_col})")

        if 1 <= clicked_row <= 8 and 1 <= clicked_col <= 8:
            if in_game and not need_promote and not checkmate and not verify:
                if not selected:
                    selected_row = clicked_row
                    selected_col = clicked_col
                    if chess.is_square_occupied(selected_row, selected_col):
                        piece = chess.get_piece(selected_row, selected_col)
                        if piece.get_color() == chess.get_turn_color():
                            selected = True
                            move_to_row = selected_row
                            move_to_col = selected_col
                        else:
                             selected = False
                    else:
                        selected = False
                else:
                    target_row = clicked_row
                    target_col = clicked_col

                    if target_row == selected_row and target_col == selected_col:
                        selected = False
                        move_to_row = selected_row
                        move_to_col = selected_col
                    else:
                        piece = chess.get_piece(selected_row, selected_col)
                        moved = chess.move(selected_row, selected_col, target_row, target_col)

                        if moved:
                            if piece.get_type() == PieceType.PAWN:
                                if (piece.get_color() == PieceColor.WHITE and target_col == 8) or \
                                   (piece.get_color() == PieceColor.BLACK and target_col == 1):
                                    need_promote = True
                                    selected_row = target_row
                                    selected_col = target_col
                                    selected = False
                                else:
                                    selected = False
                            else:
                                selected = False

                            if not need_promote:
                                chess.next_turn()
                                check = chess.in_check_state()
                                checkmate = chess.in_check_mate_state()
                                selected_row = target_row
                                selected_col = target_col
                                move_to_row = selected_row
                                move_to_col = selected_col
                        else:
                            selected = False
                            move_to_row = selected_row
                            move_to_col = selected_col
        else:
             if selected:
                 selected = False
                 move_to_row = selected_row
                 move_to_col = selected_col

    GLUT.glutPostRedisplay()


def display():
    global in_game, check, checkmate, verify, need_promote, close_game

    GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glLoadIdentity()
    GLU.gluPerspective(fovY, screen_ratio, zNear, zFar)

    GL.glMatrixMode(GL.GL_MODELVIEW)
    GL.glLoadIdentity()
    GLU.gluLookAt(
        camera_pos[0], camera_pos[1], camera_pos[2],
        camera_center[0], camera_center[1], camera_center[2],
        camera_up[0], camera_up[1], camera_up[2]
    )

    if in_game and chess:
        draw_chess_board()
        draw_board_squares()

        if selected:
            draw_valid_moves()

        draw_chess_pieces()

        draw_text(WINDOW_WIDTH - 200, 30, f"White Score: {chess.white_score}")
        draw_text(WINDOW_WIDTH - 200, 60, f"Black Score: {chess.black_score}")

        text_y = WINDOW_HEIGHT - 30
        if need_promote:
            draw_text(10, text_y, "Choose promotion: [Q]ueen [R]ook [N]ight [B]ishop")
        elif checkmate:
            winner = "White" if chess.get_turn_color() == PieceColor.BLACK else "Black"
            draw_text(10, text_y, f"Checkmate! {winner} wins. Press G for new game.")
        elif check:
            draw_text(10, text_y, "Check!")
        elif verify:
            draw_text(10, text_y, "Exit game? Press Y to confirm, ESC to cancel")
        else:
            turn_color_str = "WHITE" if chess.get_turn_color() == PieceColor.WHITE else "BLACK"
            draw_text(10, text_y, f"{turn_color_str}'s turn")
    else:
        draw_text(WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 50, "3D Chess Game")
        draw_text(WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 0, "Press G to start a new game")
        draw_text(WINDOW_WIDTH // 2 - 250, WINDOW_HEIGHT // 2 - 50, "WASD/Arrows(camera) to move, SPACE/Click to select/move")
        draw_text(WINDOW_WIDTH // 2 - 180, WINDOW_HEIGHT // 2 - 100, "ESC to exit prompt / deselect")

    if close_game:
        print("Exiting game.")
        exit(0)

    GLUT.glutSwapBuffers()


def reshape(width, height):
    global WINDOW_WIDTH, WINDOW_HEIGHT, screen_ratio
    
    WINDOW_WIDTH = width
    WINDOW_HEIGHT = height
    screen_ratio = width / height
    
    GL.glViewport(0, 0, width, height)
    GL.glMatrixMode(GL.GL_PROJECTION)
    GL.glLoadIdentity()
    GLU.gluPerspective(fovY, screen_ratio, zNear, zFar)
    
    GL.glMatrixMode(GL.GL_MODELVIEW)


def timer_function(value):
    GLUT.glutPostRedisplay()
    GLUT.glutTimerFunc(30, timer_function, 0)


def main():
    global chess
    
    GLUT.glutInit()
    GLUT.glutInitDisplayMode(GLUT.GLUT_DOUBLE | GLUT.GLUT_RGB | GLUT.GLUT_DEPTH)
    GLUT.glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    GLUT.glutCreateWindow(b"3D Chess")
    
    GL.glEnable(GL.GL_DEPTH_TEST)
    
    GL.glClearColor(0.5, 0.5, 0.5, 1.0)
    
    GLUT.glutDisplayFunc(display)
    GLUT.glutReshapeFunc(reshape)
    GLUT.glutKeyboardFunc(key_function)
    GLUT.glutSpecialFunc(special_key_function)
    GLUT.glutMouseFunc(mouse_function)
    GLUT.glutTimerFunc(30, timer_function, 0)
    
    chess = Game()
    
    GLUT.glutMainLoop()


if __name__ == "__main__":
    main()
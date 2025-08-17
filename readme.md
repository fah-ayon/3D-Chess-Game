# 3D Chess Game

A fully functional 3D chess game implemented in Python using OpenGL, featuring complete chess rules, interactive controls, and immersive 3D graphics.

## 🎮 Features

- **Complete Chess Implementation**: All standard chess pieces with proper movement rules
- **3D Graphics**: Immersive 3D board and piece rendering using OpenGL
- **Interactive Controls**: Keyboard and mouse controls for seamless gameplay
- **Visual Feedback**: 
  - Square highlighting for piece selection
  - Valid move indicators with color coding
  - Check and checkmate notifications
- **Pawn Promotion**: Full pawn promotion system when reaching the opposite end
- **Score Tracking**: Real-time score display based on captured pieces
- **Camera Controls**: 360-degree camera movement around the board

## 🛠️ Requirements

- Python 3.x
- OpenGL
- PyOpenGL
- PyOpenGL_accelerate (optional but recommended for better performance)
- NumPy

### Installation

#### Method 1: Using pip (Recommended)
```bash
pip install PyOpenGL PyOpenGL_accelerate numpy
```

#### Method 2: If pip installation fails
```bash
# For Windows users, you might need to install from wheel files
pip install --upgrade pip
pip install numpy
pip install PyOpenGL PyOpenGL_accelerate
```

#### Method 3: Alternative sources
```bash
# If you encounter issues with PyOpenGL_accelerate
pip install PyOpenGL numpy
# Or try installing from unofficial Windows binaries
pip install -f https://www.lfd.uci.edu/~gohlke/pythonlibs/ PyOpenGL PyOpenGL_accelerate
```

### System Requirements
- **Windows**: Windows 7 or later with OpenGL support
- **macOS**: macOS 10.9 or later
- **Linux**: Any modern Linux distribution with OpenGL libraries

### Troubleshooting Installation
If you encounter issues:

1. **OpenGL not found**: Make sure your graphics drivers are up to date
2. **PyOpenGL import errors**: Try installing without acceleration first:
   ```bash
   pip install PyOpenGL numpy
   ```
3. **GLUT errors**: On Linux, you might need:
   ```bash
   sudo apt-get install freeglut3-dev
   ```
4. **On macOS**: You might need to install XQuartz for X11 support

### Verifying Installation
Test your installation by running:
```python
import OpenGL.GL as GL
import OpenGL.GLUT as GLUT
import OpenGL.GLU as GLU
import numpy as np
print("All dependencies installed successfully!")
```

## 🎯 How to Play

### Starting the Game
Run the Python file to launch the game:
```bash
python game.py
```

**Note**: Make sure you have all the required dependencies installed before running the game. The game window should open automatically and display the 3D chess board.

### Game Controls

#### **Piece Movement**
- **WASD Keys**: Navigate cursor/selection around the board
  - `W` - Move up (increase column)
  - `S` - Move down (decrease column) 
  - `A` - Move left (decrease row)
  - `D` - Move right (increase row)

- **SPACE or ENTER**: Select piece / Confirm move
- **Mouse Click**: Click on squares to select pieces or make moves

#### **Camera Controls**
- **Arrow Keys**: Rotate camera around the board
  - `↑` - Move camera up
  - `↓` - Move camera down
  - `←` - Rotate camera left
  - `→` - Rotate camera right

#### **Game Management**
- **ESC**: 
  - Deselect current piece
  - Cancel pawn promotion
  - Exit game prompt
- **G**: Start a new game (available anytime)
- **Y**: Confirm game exit when prompted

#### **Pawn Promotion**
When a pawn reaches the opposite end of the board, choose promotion piece:
- **Q**: Promote to Queen
- **R**: Promote to Rook  
- **N**: Promote to Knight
- **B**: Promote to Bishop

## 🎨 Visual Elements

### Board Colors
- **Light squares**: Cream/beige color
- **Dark squares**: Brown color
- **Selected square**: Green highlight
- **Current player's piece**: Green border
- **Opponent's piece**: Red border when selected

### Move Indicators
- **Green squares**: Valid normal moves
- **Red squares**: Valid capture moves
- **Light green squares**: Special moves (castling, en passant)
- **Bright green**: Target square when piece is selected

### Piece Design
- **White pieces**: Light brown/tan color
- **Black pieces**: Dark brown/black color
- Each piece type has unique 3D geometry for easy identification

## 🏆 Game Rules

The game follows standard chess rules including:

- **Piece Movement**: All pieces move according to standard chess rules
- **Turn-based Play**: White moves first, then alternating turns
- **Capture**: Land on opponent's square to capture their piece
- **Check Detection**: Automatic detection when king is in check
- **Checkmate**: Game ends when checkmate is achieved
- **Pawn Promotion**: Pawns promote when reaching the opposite end
- **Score System**: Points awarded based on captured pieces:
  - Pawn: 1 point
  - Knight/Bishop: 3 points
  - Rook: 5 points
  - Queen: 9 points

## 🖼️ Screenshots

*Add screenshots of your game here showing:*
- ### Main Game Board
    [Main game board](img.png)


## 🧠 Technical Details

### Architecture
- **Object-Oriented Design**: Separate classes for Piece, Board, Game, and Move
- **Enum Types**: Clean categorization for pieces, colors, and move types
- **OpenGL Rendering**: Custom 3D models for each piece type
- **Event Handling**: Comprehensive keyboard and mouse input processing

### Key Classes
- `Piece`: Represents individual chess pieces with type, color, and position
- `Board`: Manages the 8x8 chess board state
- `Game`: Controls game logic, turn management, and rule validation
- `Move`: Represents chess moves with source, destination, and type

### Graphics Features
- Real-time 3D rendering with depth testing
- Dynamic lighting and shading
- Smooth camera controls with perspective projection
- Efficient rendering using OpenGL display lists

## 📁 Project Structure

```
3D-Chess-Game/
│
├── game.py  # Main game file
├── README.md                                     # Project documentation
└── OpenGL/                                      # OpenGL library files
    ├── GL/                                      # OpenGL core functions
    ├── GLU/                                     # OpenGL utility functions  
    ├── GLUT/                                    # OpenGL utility toolkit
    └── ... (other OpenGL modules)
```

## 🐛 Known Issues

- Castling and en passant moves are partially implemented
- AI opponent not included (player vs player only)

## 🔮 Future Enhancements

- [ ] AI opponent with difficulty levels
- [ ] Complete castling implementation
- [ ] En passant capture
- [ ] Game save/load functionality
- [ ] Move history and replay
- [ ] Sound effects
- [ ] Improved 3D piece models
- [ ] Multiplayer network support

## 👨‍💻 Development

This project was developed as part of a Computer Graphics course, demonstrating:
- 3D graphics programming with OpenGL
- Game state management
- User interface design
- Mathematical transformations for 3D rendering

## 📝 License

This project is created for educational purposes as part of a computer graphics course.

---

**Enjoy playing 3D Chess!** 🏁

*For any issues or suggestions, please create an issue in the repository.*
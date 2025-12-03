# Kaooa (Crows and Vulture) Game

A Python Turtle Graphics implementation of the traditional **Kaooa** (Crows and Vulture) strategy game.

## Installation
```bash
sudo apt-get install python3-tk
python3 kaooa.py
```

## Logic Overview
- The board is a **10-pointed star (pentagram)** drawn using trigonometric calculations.  
- **Crows (black)** aim to trap the **Vulture (red)** by occupying all its adjacent positions.  
- The **Vulture** can **kill** a crow by jumping over it into an empty spot.  
- Turns alternate:
  - First, all **7 crows** are placed.
  - Then crows can **move** to adjacent nodes.
- **Win Conditions**:
  - Vulture kills 4 crows → *Vulture wins* 
  - Vulture gets trapped → *Crows win*

## Key Concepts
- Uses **cos/sin** for star-point geometry.  
- Maintains **adjacency and kill rules** via dictionaries.  
- Handles user clicks and moves using **Turtle graphics**.

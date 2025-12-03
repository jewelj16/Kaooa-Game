import turtle
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
BOARD_CENTER = (0, 0)
OUTER_RADIUS = 300
POSITION_RADIUS = 15
CROW_COLOR = "black"
HAWK_COLOR = "red"
EMPTY_COLOR = "gray"
BORDER_COLOR = "black"
MAX_CROWS = 7
CROWS_TO_KILL = 4

KAOOA_ADJACENCY = {
    0: [1, 9],
    2: [1, 3],
    4: [3, 5],
    6: [5, 7],
    8: [7, 9],

    1: [0, 2, 9, 3],
    3: [2, 4, 1, 5],
    5: [4, 6, 3, 7],
    7: [6, 8, 5, 9],
    9: [8, 0, 7, 1]
}

KILL_CROWS = [
    [(3, 1), (7, 9)], 
    [(8, 9), (4, 3)], 
    [(9, 1), (5, 3)],
    [(6, 5), (0, 1)],
    [(7, 5), (1, 3)],
    [(8, 7), (2, 3)],
    [(9, 7), (3, 5)],
    [(0, 9), (4, 5)],
    [(5, 7), (1, 9)],
    [(2, 1), (6, 7)]
]

message_log = ["CROWS KILLED: 0", "VULTURE: CLICK CIRCLE TO MOVE  ||  CROW: CLICK CIRCLE TO ADD NEW"]

def get_star_points(center, r_outer, r_inner):
    """
    Calculates the 10 coordinates for the Kaooa board.
    """
    points = []
    angle_step = 360 / 10
    for i in range(10):
        radius = r_outer if i % 2 == 0 else r_inner
        angle = 90 - (i * angle_step)
        x = center[0] + radius * math.cos(math.radians(angle))
        y = center[1] + radius * math.sin(math.radians(angle))
        points.append((x, y))
    return points

def calculate_inner_radius(r_outer):
    """Calculates the inner radius of a pentagram formed by a specific outer radius."""
    return r_outer * (math.cos(math.radians(72)) / math.cos(math.radians(36)))

class KaooaBoard:
    def __init__(self):
        self.screen = turtle.Screen()
        self.screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.screen.title("Kaooa Prototype (Crows & Vulture)")
        self.screen.setworldcoordinates(-SCREEN_WIDTH/2, -SCREEN_HEIGHT/2, SCREEN_WIDTH/2, SCREEN_HEIGHT/2)
        self.screen.tracer(0)

        self.drawer = turtle.Turtle()
        self.drawer.hideturtle()
        self.drawer.speed(0)

        self.pen = turtle.Turtle()
        self.pen.hideturtle()
        self.pen.penup()
        self.pen.goto(0, SCREEN_HEIGHT/2 - 50)
        
        self.number_writer = turtle.Turtle()
        self.number_writer.hideturtle()
        self.number_writer.penup()
        self.number_writer.color("white")

        self.r_inner = calculate_inner_radius(OUTER_RADIUS)
        self.positions = get_star_points(BOARD_CENTER, OUTER_RADIUS, self.r_inner)
        self.board_state = [None] * 10
        self.current_turn = 'crow'
        self.piece_count = 0
        self.crow_count = 0
        
        self.hawk_position = None 
        self.killed_crows = 0

        self.draw_board()
        self.draw_position_numbers()
        self.update_ui()
        self.screen.onclick(self.handle_click)
        self.screen.update()
        self.display_messages()

    def display_invalid_message(self):
        """Displays 'INVALID' in the center of the screen for 1 second (non-blocking)."""
        if not hasattr(self, 'invalid_pen'):
            self.invalid_pen = turtle.Turtle()
            self.invalid_pen.hideturtle()
            self.invalid_pen.penup()
        
        self.invalid_pen.goto(0, 0)
        self.invalid_pen.write("INVALID MOVE", align="center", font=("Arial", 24, "bold"))
        self.screen.update()
        
        self.screen.ontimer(self.clear_invalid_message, 1000)

    def clear_invalid_message(self):
        """Helper function to clear the invalid message."""
        if hasattr(self, 'invalid_pen'):
            self.invalid_pen.clear()
            self.screen.update()

    def display_messages(self):
        """Displays all messages from the message log in the bottom left of the screen."""
        if not hasattr(self, 'message_pen'):
            self.message_pen = turtle.Turtle()
            self.message_pen.hideturtle()
            self.message_pen.penup()
        
        self.message_pen.clear()
        
        start_x = -self.screen.window_width() // 2 + 20
        start_y = -self.screen.window_height() // 2 + 20
        
        line_height = 20
        for i, message in enumerate(message_log):
            self.message_pen.goto(start_x, start_y + (i * line_height))
            self.message_pen.write(message, align="left", font=("Arial", 12, "normal"))
        
        self.screen.update()

    def add_message(self, message):
        """Adds a new message to the log and refreshes the display."""
        global message_log
        
        message_log.append(message)
        
        if len(message_log) > 10:
            message_log = message_log[-10:]
        
        self.display_messages()

    def draw_board(self):
        """Draws the pentagram lines and the 10 initial gray position circles."""
        self.drawer.clear()
        self.drawer.pencolor(BORDER_COLOR)
        self.drawer.pensize(3)
        
        star_indices = [0, 4, 8, 2, 6, 0] 
        self.drawer.penup()
        self.drawer.goto(self.positions[star_indices[0]])
        self.drawer.pendown()
        for i in star_indices[1:]:
            self.drawer.goto(self.positions[i])
        self.drawer.penup()
        
        inner_indices = [1, 3, 5, 7, 9, 1] 
        self.drawer.goto(self.positions[inner_indices[0]])
        self.drawer.pendown()
        for i in inner_indices[1:]:
            self.drawer.goto(self.positions[i])
        self.drawer.penup()

        for x, y in self.positions:
            self.draw_circle(x, y, EMPTY_COLOR, BORDER_COLOR)

    def draw_position_numbers(self):
        """Writes the index number (0-9) inside each position circle."""
        self.number_writer.clear()
        y_offset = -8 
        for i, (x, y) in enumerate(self.positions):
            self.number_writer.goto(x, y + y_offset)
            self.number_writer.write(
                str(i), 
                align="center", 
                font=("Arial", 12, "bold")
            )
            
    def draw_circle(self, x, y, fill_color, border_color):
        """Draws a circle at (x, y) with a given fill and border color."""
        self.drawer.goto(x, y - POSITION_RADIUS)
        self.drawer.pencolor(border_color)
        self.drawer.fillcolor(fill_color)
        self.drawer.begin_fill()
        self.drawer.circle(POSITION_RADIUS)
        self.drawer.end_fill()

    def update_ui(self):
        """Updates the current turn text on the screen."""
        self.pen.clear()
        print("Placed Crow - Going to update UI!!")
        player_name = "Crows" if self.current_turn == 'crow' else "Vultures"
        color = CROW_COLOR if self.current_turn == 'crow' else HAWK_COLOR
        
        text = f"Current Turn: {player_name.upper()} ({color.upper()})"
        
        self.pen.pencolor(color)
        self.pen.write(text, align="center", font=("Arial", 24, "bold"))
        self.screen.update()

    def get_clicked_position(self, click_x, click_y):
        """Checks if the click is within the boundary of any position circle."""
        for i, (px, py) in enumerate(self.positions):
            distance = math.sqrt((click_x - px)**2 + (click_y - py)**2)
            if distance <= POSITION_RADIUS:
                return i
        return None
    
    def kill_crow(self, x, j):
        if self.board_state[j] is not None:
            return (False, -1)
              
        (z, y), (b, a) = KILL_CROWS[x]
        if (z == j and self.board_state[y]=='crow'):
            return (True, y)
        
        if (b == j and self.board_state[a]=='crow'):
            return (True, a)

        return (False, -1)
    
    def remove_piece(self, index):
        """
        Removes a piece from the board at the given index, updating the game state
        and visually reverting the position to the EMPTY_COLOR.
        """
        
        if self.board_state[index] is not None:
            if self.board_state[index] == 'hawk':
                self.hawk_position = None
                
            self.board_state[index] = None
            self.piece_count -= 1
            
            pos_x, pos_y = self.positions[index]
            self.draw_circle(pos_x, pos_y, EMPTY_COLOR, BORDER_COLOR)
            
            self.number_writer.clear()
            self.draw_position_numbers()
            
            print(f"Piece removed from index: {index}. Remaining pieces: {self.piece_count}")
            self.screen.update()
        else:
            print(f"No piece found at index {index} to remove.")

    def announce_full_display_message(self, msg):
        """Clears the screen, resets tracers, and displays the Crow victory message."""
        
        self.screen.clear()
        
        self.screen.setup(width=SCREEN_WIDTH, height=SCREEN_HEIGHT)
        self.screen.setworldcoordinates(-SCREEN_WIDTH/2, -SCREEN_HEIGHT/2, 
                                        SCREEN_WIDTH/2, SCREEN_HEIGHT/2)
        self.screen.tracer(1)

        self.pen.hideturtle()
        self.pen.penup()
        self.pen.goto(0, 0)
        
        self.pen.color(CROW_COLOR) 
        self.pen.write(
            f"{msg}", 
            align="center", 
            font=("Arial", 48, "bold")
        )
        
        self.screen.onclick(None)
        self.screen.update()

    def handle_click(self, x, y):
        """Processes a mouse click event for placing a piece."""
        clicked_pos_index = self.get_clicked_position(x, y)

        if clicked_pos_index is not None:
            if (self.current_turn == 'crow') and self.board_state[clicked_pos_index] == 'crow' and self.crow_count == MAX_CROWS:
                res = self.place_piece(clicked_pos_index)
                if (res==-1):
                    return

            if self.board_state[clicked_pos_index] is None:
                if ((self.current_turn == 'hawk') and (self.hawk_position is not None) and (clicked_pos_index not in KAOOA_ADJACENCY[self.hawk_position])):
                    print("Cannot hawk place to this index")

                    killed, killed_crow = self.kill_crow(self.hawk_position, clicked_pos_index)
                    if not killed:
                        print("Not a kill operation")
                        self.display_invalid_message()
                        return

                    self.killed_crows += 1
                    self.remove_piece(killed_crow)
                    print(f"Killed crow at index {killed_crow}")
                    message_log[0] = f"CROWS KILLED: {self.killed_crows}"
                    self.display_messages()

                    if (self.killed_crows == CROWS_TO_KILL):
                        print("VULTURE WON\n GAME OVER !!")
                        self.announce_full_display_message("VULTURE WON\n GAME OVER !!")
                        return

                res = self.place_piece(clicked_pos_index)
                if (res==-1):
                    return
                
                self.current_turn = 'hawk' if self.current_turn == 'crow' else 'crow'
                
                self.update_ui()
                self.screen.update()


            else:
                if (self.current_turn == 'crow') and self.board_state[clicked_pos_index] == 'crow' and self.crow_count == MAX_CROWS:
                    pass
                else:
                    self.display_invalid_message()

            if self.hawk_position is not None:
                flag = True
                for ind in KAOOA_ADJACENCY[self.hawk_position]:
                    if self.board_state[ind] is None:
                        flag = False

                if (flag):
                    print("CROWS WON. GAME OVER !!")
                    self.announce_full_display_message("CROWS WON\n GAME OVER !!")

    def _crow_destination_handler(self, x, y):
        """
        Handles the second click (the destination) during a Crow's move.
        This function is temporarily assigned to the screen's click event.
        """
        new_index = self.get_clicked_position(x, y)
        start_index = self.moving_piece_start_index

        self.screen.onclick(self.handle_click)
        res = False

        pos_x = self.moving_piece_x
        pos_y = self.moving_piece_y
        color = CROW_COLOR
        
        if new_index is not None:
            if new_index == start_index:
                print("Move cancelled: Clicked the same position.")
                self.draw_circle(pos_x, pos_y, color, BORDER_COLOR)
            
            elif self.board_state[new_index] is not None:
                print(f"Invalid Crow move: Position {new_index} is occupied.")
                self.draw_circle(pos_x, pos_y, color, BORDER_COLOR)
                self.display_invalid_message()

            elif new_index not in KAOOA_ADJACENCY[start_index]:
                print(f"Invalid Crow move: Position {new_index} is not adjacent to {start_index}.")
                self.draw_circle(pos_x, pos_y, color, BORDER_COLOR)
                self.display_invalid_message()

            elif self.crow_count < MAX_CROWS:
                print("Cant move crow. Only possible to place a new one")
                self.draw_circle(pos_x, pos_y, color, BORDER_COLOR)

            else:
                print(f"Crow moving from {start_index} to {new_index}.")
                self.remove_piece(start_index)
                print("Trying to place crow")
                op = self.place_piece(new_index, bounce=True)
                if (op==0):
                    print("Placed Crow !!")
                    print("Crow move success")
                    self.current_turn = 'hawk' if self.current_turn == 'crow' else 'crow'
                    self.update_ui()
                    res = True

                if self.hawk_position is not None:
                    flag = True
                    for ind in KAOOA_ADJACENCY[self.hawk_position]:
                        if self.board_state[ind] is None:
                            flag = False

                    if (flag):
                        print("CROWS WON. GAME OVER !!")
                        self.announce_full_display_message("CROWS WON\n GAME OVER !!")
                
                self.screen.update()
                return
        self.draw_position_numbers()
        self.update_ui()

    def move_crow(self, prev_index, pos_x, pos_y):
        """
        Initiates the two-click sequence for moving a Crow.
        1. Prompts the user to select the destination.
        2. Temporarily registers a new click handler to capture the destination.
        """

        self.pen.clear()
        self.pen.pencolor(CROW_COLOR)
        self.pen.write(
            f"Move Crow from {prev_index}. Click destination circle.", 
            align="center", 
            font=("Arial", 24, "bold")
        )
        self.screen.update()

        self.moving_piece_start_index = prev_index
        self.moving_piece_x = pos_x
        self.moving_piece_y = pos_y
        
        self.screen.onclick(self._crow_destination_handler)

    def place_piece(self, index, bounce=False):
        """Fills the circle at the given index with the current player's color and updates state."""        
        pos_x, pos_y = self.positions[index]
 
        if (self.current_turn == 'crow') and (self.crow_count == MAX_CROWS) and (not bounce):
            if (self.board_state[index] is None):
                print("Current slot is empty. Pick a crow")
                self.display_invalid_message()
                return -1
            
            if (self.board_state[index] == 'hawk'):
                print("Current slot has vulture. Pick another index")
                self.display_invalid_message()
                return -1
            
            valid_move_exists = False
            for nei in KAOOA_ADJACENCY[index]:
                if self.board_state[nei] is None:
                    valid_move_exists = True
                    break

            if (not valid_move_exists):
                print("No Valid Move Exists for Crow")
                self.display_invalid_message()
                return -1

            self.draw_circle(pos_x, pos_y, "blue", BORDER_COLOR)
            self.draw_position_numbers()
            self.move_crow(index, pos_x, pos_y)
            print("Placed Successfully")
            return 0
        
        color = CROW_COLOR if self.current_turn == 'crow' else HAWK_COLOR
        
        self.draw_circle(pos_x, pos_y, color, BORDER_COLOR)
        
        self.board_state[index] = self.current_turn
        self.piece_count += 1
        
        if self.current_turn == 'hawk':
            prev_position = self.hawk_position
            if prev_position is not None:
                self.remove_piece(prev_position)
            self.hawk_position = index
            print(f"Vulture placed at index: {self.hawk_position}")

        if (self.current_turn == 'crow') and (self.crow_count < MAX_CROWS):
            self.crow_count += 1

        if (self.crow_count == MAX_CROWS):
            message_log[1] = "VULTURE: CLICK CIRCLE TO MOVE  ||  CROW: CLICK SOURCE THEN DESTINATION TO MOVE."
            self.display_messages()
        
        self.number_writer.clear() 
        self.draw_position_numbers()
        return 0

    """
        If All Crows are present in the board then
            you will call a new method to ask you to click on circle 1 and then circle 2
    """

    def start(self):
        """Starts the turtle main loop."""
        print("Kaooa Prototype Started. Click on the numbered gray circles to place pieces.")
        self.screen.mainloop()

if __name__ == "__main__":
    game = KaooaBoard()
    game.start()

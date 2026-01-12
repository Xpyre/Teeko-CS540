import copy
import random

class TeekoPlayer:
    """ An object representation for an AI game player for the game Teeko.
    """
    pieces = ['b', 'r']
    max_depth = 2

    def __init__(self):
        """ Initializes a TeekoPlayer object by randomly selecting red or black as its
        piece color.
        """
        self.board = [[' ' for j in range(5)] for i in range(5)]
        self.my_piece = random.choice(self.pieces)
        self.opp = self.pieces[0] if self.my_piece == self.pieces[1] else self.pieces[1]

    def make_move(self, state):
        """ 
        Selects a (row, col) space for the next move using minimax with a depth cutoff.
        You may assume that whenever this function is called, it is this player's turn
        to move.

        Args:
            state (list of lists): the current state of the game. This should NOT be
                modified within this method.

        Return:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.
        """
        successors = self.succ(state, self.my_piece)

        if not successors:
            for r in range(5):
                for c in range(5):
                    if state[r][c] == ' ':
                        return [(r, c)]
            return [(0, 0)]

        best_val = float("-inf")
        best_move = successors[0][1]

        for succ_state, move in successors:
            val = self.min_value(succ_state, 1)
            if val > best_val:
                best_val = val
                best_move = move

        return best_move

    def succ(self, state, my_piece): 
        """
        Generate a list of valid successors for the current game state when playing
        with piece `my_piece`.

        Each successor is returned as a tuple (new_state, move), where:
          - new_state is a deep copy of the board after the move
          - move is in the same format required by make_move():
              [(row, col)] during drop phase
              [(row, col), (source_row, source_col)] during move phase
        """
        successors = []

        piece_count = 0
        for r in range(5):
            for c in range(5):
                if state[r][c] != ' ':
                    piece_count += 1
        drop_phase = piece_count < 8

        if drop_phase:
            for r in range(5):
                for c in range(5):
                    if state[r][c] == ' ':
                        new_state = copy.deepcopy(state)
                        new_state[r][c] = my_piece
                        move = [(r, c)]
                        successors.append((new_state, move))
        else:
            for r in range(5):
                for c in range(5):
                    if state[r][c] == my_piece:
                        for dr in (-1, 0, 1):
                            for dc in (-1, 0, 1):
                                if dr == 0 and dc == 0:
                                    continue
                                nr = r + dr
                                nc = c + dc
                                if 0 <= nr < 5 and 0 <= nc < 5 and state[nr][nc] == ' ':
                                    new_state = copy.deepcopy(state)
                                    new_state[r][c] = ' '
                                    new_state[nr][nc] = my_piece
                                    move = [(nr, nc), (r, c)]
                                    successors.append((new_state, move))

        return successors
    
    def opponent_move(self, move):
        """ Validates the opponent's next move against the internal board representation.

        Args:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.
        """
        if len(move) > 1:
            source_row = move[1][0]
            source_col = move[1][1]
            if source_row != None and self.board[source_row][source_col] != self.opp:
                self.print_board()
                print(move)
                raise Exception("You don't have a piece there!")
            if abs(source_row - move[0][0]) > 1 or abs(source_col - move[0][1]) > 1:
                self.print_board()
                print(move)
                raise Exception("Illegal move: Can only move to an adjacent space")
        if self.board[move[0][0]][move[0][1]] != ' ':
            raise Exception("Illegal move detected")
        self.place_piece(move, self.opp)

    def place_piece(self, move, piece):
        """ Modifies the board representation using the specified move and piece

        Args:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.

                This argument is assumed to have been validated before this method
                is called.
            piece (str): the piece ('b' or 'r') to place on the board
        """
        if len(move) > 1:
            self.board[move[1][0]][move[1][1]] = ' '
        self.board[move[0][0]][move[0][1]] = piece

    def print_board(self):
        """ Formatted printing for the board """
        for row in range(len(self.board)):
            line = str(row) + ": "
            for cell in self.board[row]:
                line += cell + " "
            print(line)
        print("   A B C D E")

    
    def heuristic_game_value(self, state):
        """ 
        Define the heuristic game value of the current board state taking into account
        players and opponents.

        Args:
            state (list of lists): either the current state of the game as saved in
                this TeekoPlayer object, or a generated successor state.

        Returns:
            float heuristic_val (heuristic computed for the game state), between -1 and 1.
        """
        gv = self.game_value(state)
        if gv != 0:
            return float(gv)

        score = 0.0
        lines = []

        for r in range(5):
            for c in range(2):
                lines.append([state[r][c+i] for i in range(4)])
        for c in range(5):
            for r in range(2):
                lines.append([state[r+i][c] for i in range(4)])
        for r in range(2):
            for c in range(2):
                lines.append([state[r+i][c+i] for i in range(4)])
        for r in range(3, 5):
            for c in range(2):
                lines.append([state[r-i][c+i] for i in range(4)])
        for r in range(4):
            for c in range(4):
                lines.append([state[r][c], state[r][c+1],
                              state[r+1][c], state[r+1][c+1]])

        for line in lines:
            my_count = 0
            opp_count = 0
            for x in line:
                if x == self.my_piece:
                    my_count += 1
                elif x == self.opp:
                    opp_count += 1
            if my_count > 0 and opp_count == 0:
                score += my_count * my_count
            elif opp_count > 0 and my_count == 0:
                score -= opp_count * opp_count

        heuristic_val = score / 10.0
        if heuristic_val > 1.0:
            heuristic_val = 1.0
        if heuristic_val < -1.0:
            heuristic_val = -1.0

        return heuristic_val
 
    def game_value(self, state):
        """ 
        Checks the current board status for a win condition.

        Args:
            state (list of lists): either the current state of the game as saved in
                this TeekoPlayer object, or a generated successor state.

        Returns:
            int: 1 if this TeekoPlayer wins, -1 if the opponent wins, 0 if no winner
        """
        def check_piece(piece):
            for r in range(5):
                for c in range(2):
                    ok = True
                    for i in range(4):
                        if state[r][c+i] != piece:
                            ok = False
                            break
                    if ok:
                        return True
            for c in range(5):
                for r in range(2):
                    ok = True
                    for i in range(4):
                        if state[r+i][c] != piece:
                            ok = False
                            break
                    if ok:
                        return True
            for r in range(2):
                for c in range(2):
                    ok = True
                    for i in range(4):
                        if state[r+i][c+i] != piece:
                            ok = False
                            break
                    if ok:
                        return True
            for r in range(3, 5):
                for c in range(2):
                    ok = True
                    for i in range(4):
                        if state[r-i][c+i] != piece:
                            ok = False
                            break
                    if ok:
                        return True
            for r in range(4):
                for c in range(4):
                    if (state[r][c] == piece and
                        state[r][c+1] == piece and
                        state[r+1][c] == piece and
                        state[r+1][c+1] == piece):
                        return True
            return False

        if check_piece(self.my_piece):
            return 1
        if check_piece(self.opp):
            return -1
        return 0
    
    def max_value(self, state, depth):
        """
        Helper function to implement the max part of minimax.

        Args:
            state: current board state
            depth: current depth in the search tree

        Returns:
            float: estimated value of this state for the max player
        """
        gv = self.game_value(state)
        if gv != 0 or depth >= self.max_depth:
            return self.heuristic_game_value(state)

        successors = self.succ(state, self.my_piece)
        if not successors:
            return self.heuristic_game_value(state)

        value = float("-inf")
        for succ_state, move in successors:
            v = self.min_value(succ_state, depth + 1)
            if v > value:
                value = v
        return value

    def min_value(self, state, depth):
        """
        Helper function to implement the min part of minimax (opponent's turn).

        Args:
            state: current board state
            depth: current depth in the search tree

        Returns:
            float: estimated value of this state for the max player
        """
        gv = self.game_value(state)
        if gv != 0 or depth >= self.max_depth:
            return self.heuristic_game_value(state)

        successors = self.succ(state, self.opp)
        if not successors:
            return self.heuristic_game_value(state)

        value = float("inf")
        for succ_state, move in successors:
            v = self.max_value(succ_state, depth + 1)
            if v < value:
                value = v
        return value


def main():
    """ Minimal main for non-interactive execution. """
    ai = TeekoPlayer()
    ai.print_board()


if __name__ == "__main__":
    main()

#====================================================================================================#
# Imports:                                                                                           #
#====================================================================================================#

from typing import Any, List, Tuple, Optional

#====================================================================================================#
# Play Function:                                                                                     #
#====================================================================================================#

def play(board:List[List[int]], choices:List[int], player:int, memory:Any) -> Tuple[int, Any]:
    '''Your team's player.

        Arguments:
            board (List[List[int]]): the game plan as a list of columns. Each column is a list of integer ids signifying the player who placed the piece.
            choices     (List[int]): the possible moves allowed by the game rules.
            player            (int): integer id of the current player in the game plan.
            memory            (any): persistent information passed as the second output in the previous round. Initialized with None.

        Returns   (Tuple[int, Any]): A tuple of the selected column (int) and the memory object for the next iteration (can be anything).
    '''

    # your code goes here:
    enemy = (player + 1) % 2

    # First play
    if not memory:
        if len(board) == 3 and board[1] == [enemy]:
            first_play = 1
        else:
            first_play = 0
        memory = [first_play]
        return first_play, memory

    # One last choice
    if len(choices) == 1:
        last_choice = choices[0]
        memory.append(last_choice)
        return last_choice, memory


    def count_sequential_pieces(
        board: List[List[int]],
        start_row: int,
        start_col: int,
        delta_row: int,
        delta_col: int,
        player: int,
    ) -> int:
        '''Helper function to count consecutive pieces of the current player in a given direction.'''
        count = 0
        row, col = start_row, start_col
        while 0 <= col < len(board) and 0 <= row < len(board[col]):
            if board[col][row] == player:
                count += 1
            else:
                break
            row += delta_row
            col += delta_col
        return count

    def calculate_score(board: List[List[int]], player: int) -> int:
        '''Calculates the score (max sequence length) for the player on the current board.'''
        score = 0

        # Check the entire board for maximum sequential pieces for the player.
        for col in range(len(board)):
            for row in range(len(board[col])):
                if board[col][row] == player:
                    # Check all directions for sequential pieces.

                    # Horizontal (to the right)
                    score = max(
                        score, count_sequential_pieces(board, row, col, 0, 1, player)
                    )

                    # Vertical (upwards)
                    score = max(
                        score, count_sequential_pieces(board, row, col, 1, 0, player)
                    )

                    # Diagonal (up-right)
                    score = max(
                        score, count_sequential_pieces(board, row, col, 1, 1, player)
                    )

                    # Diagonal (up-left)
                    score = max(
                        score, count_sequential_pieces(board, row, col, 1, -1, player)
                    )

        return score

    def simulate_move(
        board: List[List[int]], move: int, player: int
    ) -> List[List[int]]:
        '''Simulates a move by placing a piece in the given column.'''
        simulated_board = [col[:] for col in board]  # Deep copy of the board
        simulated_board[move].append(
            player
        )  # Place the player's piece in the chosen column
        return simulated_board

    def best_move_increase_score(board: List[List[int]], choices: List[int], player: int) -> Optional[int]:
        '''Determines the best move for the input player in order to try to increase their score the most'''
        best_move = None
        new_score = 0
        highest_score_increase = 0
        original_score = calculate_score(board, player)

        # Loop through each possible move and simulate each resulting score
        for move in choices:
            simulated_board = simulate_move(board, move, player)
            simulated_score = calculate_score(simulated_board, player)
            score_increase = simulated_score - original_score
            is_best_move = False

            # Update best move if the new move results in the highest new score or if, maintaining the previous highest score, the new move will be played on a column that already has our pieces and no enemy pieces
            if score_increase > highest_score_increase or (
                score_increase == highest_score_increase and board[move] and
                (player + 1) % 2 not in board[move]
            ):
                is_best_move = True

            # If not, update best move if, maintaining the previous highest score, the new move will be played on a column where the last piece is ours
            if not is_best_move and score_increase == highest_score_increase and board[move]:
                if board[move][-1] == player:
                    is_best_move = True

            if is_best_move:
                new_score = simulated_score
                highest_score_increase = score_increase
                best_move = move

        # If no best move was found, the best move would be simply to play in the column with the less pieces
        if best_move is None and choices:
            list_lengths = [(i, len(board[i])) for i in choices]
            best_move, _ = min(list_lengths, key=lambda x: x[1])

        return best_move, new_score, original_score


    player_best_move, player_new_score, player_original_score = (
        best_move_increase_score(board, choices, player)
    )
    enemy_best_move, enemy_new_score, enemy_original_score = best_move_increase_score(
        board, choices, enemy
    )

    if (not player_new_score and not enemy_new_score) or player_original_score >= enemy_new_score or (len(board) == 3 and player_original_score == 1 and sum(col.count(player) for col in board) == 2):
        simulated_best_board = simulate_move(board, player_best_move, player)
        new_choices = [i for i, col in enumerate(simulated_best_board) if len(col) < len(simulated_best_board)]
        enemy_sec_best_move, enemy_sec_new_score, enemy_sec_original_score = best_move_increase_score(simulated_best_board, new_choices, enemy)

        if len(choices) > 1 and (enemy_sec_new_score > player_original_score and len(board) != 3) or (len(board) == 3 and enemy_sec_new_score > player_new_score):
            reduced_choices = choices.copy()
            reduced_choices.remove(player_best_move)
            player_best_move, player_new_score, player_original_score = (best_move_increase_score(board, reduced_choices, player))

        best_move = player_best_move

    elif player_new_score and player_new_score >= enemy_new_score:
        best_move = player_best_move

    elif enemy_new_score > player_new_score or enemy_original_score > player_new_score:
        best_move = enemy_best_move


    memory.append(best_move)

    return best_move, memory

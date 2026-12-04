import random
import copy

from Atomas import Atomas

class HeuristicAgent: #only code made by partner
    def get_move(board: list, center: int, moves: int) -> int:
        """Choose a legal move using a simple heuristic."""

        n = len(board)

        if n == 0:
            return 0

        # Negative move counts allow a special -1 action.
        if moves < 0:
            return -1

        legal_count = min(n, moves)

        if legal_count <= 0:
            return 0

        # Minus removes an existing atom.
        if center == -1:
            return max(
                range(legal_count),
                key=lambda i: (
                    board[(i - 1) % n] == board[(i + 1) % n],
                    -board[i],
                ),
            )

        # Neutrino duplicates an existing atom.
        if center == -3:
            return max(
                range(legal_count),
                key=lambda i: (
                    board[(i - 1) % n] == board[i],
                    board[(i + 1) % n] == board[i],
                ),
            )

        best_move = 0
        best_score = float("-inf")

        for i in range(legal_count):
            left = board[(i - 1) % n]
            right = board[i]

            score = 0

            # Prefer placements that bring equal atoms together.
            if left == right and left > 0:
                score += 10

            # Prefer matching neighboring atoms.
            if center > 0:
                if left == center:
                    score += 5
                if right == center:
                    score += 5

            # Prefer placements near a Plus atom.
            if center == 0:
                if left > 0 and right > 0 and left == right:
                    score += 20

            # Avoid inserting next to special atoms unless useful.
            if left < 0 or right < 0:
                score -= 2

            if score > best_score:
                best_score = score
                best_move = i

        return best_move

class SARSA:
    def __init__(self, alpha, gamma, epsilon, default_q=-50):
        self.Q = {}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.default_q = default_q

        self.previous_state = None
        self.previous_action = None
        self.previous_score = None
        self.previous_max_atom = None
        self.previous_board_length = None

    def _verify(self, state, actions):
        if state not in self.Q:
            self.Q[state] = {}

        for action in actions:
            if action not in self.Q[state]:
                self.Q[state][action]= (0 if state is None else self.default_q - .5 + random.random())

    def get_actions(self, moves, center):
        if moves < 0:
            return [-1] + list(range(abs(moves) - 1))
        elif center == -1:
            return list(range(moves-1))
        return list(range(moves))

    def policy(self, state, actions):
        self._verify(state, actions)
        return max(actions, key=lambda action: self.Q[state][action])

    def soft_probs(self, state, actions):
        action_probs= {action: self.epsilon / len(actions) for action in actions}

        best_action= self.policy(state, actions)
        action_probs[best_action] += 1 - self.epsilon

        return action_probs

    def soft_policy(self, state, actions):
        action_probs= self.soft_probs(state, actions)

        return random.choices(list(action_probs.keys()),weights=list(action_probs.values()), k=1)[0]

    @staticmethod
    def reward(old_score, new_score, old_max_atom, new_max_atom, old_board_length, new_board_length):
        score = new_score - old_score
        max_atom= new_max_atom - old_max_atom
        board_length= new_board_length - old_board_length

        if new_board_length >= 19:
            return -100

        return score + max_atom - board_length

    @staticmethod
    def board_to_state(board, center):
        if board != None and len(board) != 0:
            temp= center if center >= 1 else float("inf")
            min_value= min(min(board), temp) + 1

            normalized_board = tuple(
                atom - min_value for atom in board
            )
            normalized_center = (center - min_value) if center >= 1 else center
                
            return (tuple(normalized_board), normalized_center)
        else:
            return (tuple(board), center)

    def learn(self, state, action, reward, next_state, next_action, next_actions):
        self._verify(state, [action])

        current_q= self.Q[state][action]

        if next_state is None:
            future_q = 0
        else:
            self._verify(next_state, next_actions)
            future_q = self.Q[next_state][next_action]

        self.Q[state][action]= current_q + self.alpha * (reward + self.gamma * future_q - current_q)

    def get_move(self, game: Atomas) -> int:
            """Use SARSA to choose next move"""

            board= game.board
            center= game.center
            moves= len(board)
            if game.minus_flag:
                moves *= -1
    
            length= len(board)
            max_atom= max(board, default=0)
    
            state= self.board_to_state(board, center)
            actions= self.get_actions(moves, center)
            action= self.soft_policy(state, actions)

            if self.previous_state is not None:
                reward= self.reward(self.previous_score, score, self.previous_max_atom, max_atom, self.previous_board_length, length)
                self.learn(self.previous_state, self.previous_action, reward, state, action, actions)

            self.previous_state = state
            self.previous_action = action
            self.previous_score = score
            self.previous_max_atom = max_atom
            self.previous_board_length = length
    
            return action

class Rollout:
    def __init__(self, depth):
        self.depth= depth

    def score_state(self, game):
        board_length= len(game.board)

        pluscount=0
        for atom in game.board:
            if atom == 0:
                pluscount+=1

        if board_length >= 19:
            return -100

        return -board_length-pluscount

    def get_move(self, game: Atomas) -> int:
        actions= game.get_moves()
        return self.rollout_sim(game, actions, self.depth)       
                
    def rollout_sim(self, game, actions, depth):
        if depth == 0:
            return (None, self.score_state(game))
        elif self.score_state(game) == -100:
            return (0, -100)
        else:
            best_value= -float("inf")
            best_action= None
            for action in actions:
                total_value = 0
                samples= (2*depth)-1
                for _ in range(samples):
                    gameState = copy.deepcopy(game)
                    gameState.act(action)

                    next_actions = gameState.get_moves()
                    value = self.rollout_sim(gameState, next_actions, depth - 1)[1]

                    total_value += value

                average_value = total_value / samples
                if value > best_value:
                    best_value= value
                    best_action= action
            return (best_action, best_value)

class Beam:
    def __init__(self, depth, beam):
        self.beam= beam
        self.depth= depth

    def score_state(self, game):
        board_length= len(game.board)
        
        pluscount=0
        for atom in game.board:
            if atom == 0:
                pluscount+=1

        if board_length >= 19:
            return -100

        return -board_length-pluscount

    def get_move(self, game: Atomas) -> int:
        actions= game.get_moves()
        return self.beam_sim(game, actions, self.depth)       
                
    def beam_sim(self, game, actions, depth):
        if depth == 0 or not actions:
            return (None, self.score_state(game))
        elif self.score_state(game) == -100:
            return (0, -100)
        else:
            
            best_value = -float("inf")
            best_action = None
            beam_list = []

            for action in actions:
                gameState = copy.deepcopy(game)
                gameState.act(action)

                score = self.score_state(gameState)
                beam_list.append((gameState, score, action))

            beam_list.sort(key=lambda item: item[1], reverse=True)
            beam_list = beam_list[:self.beam]

            for state, _, action in beam_list:
                samples = (2 * depth) - 1
                total_value = 0

                for _ in range(samples):
                    next_actions = state.get_moves()
                    value = self.beam_sim(state, next_actions, depth - 1)[1]
                    total_value += value

                average_value = total_value / samples

                if average_value > best_value:
                    best_value = average_value
                    best_action = action

            return (best_action, best_value)
        
class MCTS:
    pass
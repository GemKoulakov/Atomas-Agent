import random

class HeuristicAgent:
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

    def get_move(self, board: list, center: int, moves: int, score: int) -> int:
            """Use SARSA to choose next move"""
    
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
    def __init__(self, alpha, gamma, epsilon, depth):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.depth= depth
        
    def get_move(self, board: list, center: int, moves: int, score):
        state= (board, center)
        return self.rollout_sim(state, moves, self.depth, score)
                
    def score_state(state, score):
        max_atom= 0
        
        for atom in state[0]:
            max_atom= max(max_atom, atom)
            
        board_length= len(state[0])

        if board_length >= 19:
            return -100

        return score + max_atom - board_length
    
    def rollout_sim(self, state, moves, depth, score):
        if depth <= 0:
            actions= self.get_actions(state[0], state[1], moves)
            
            for action in actions:
                board= self.commit(state, action)
                center= self.generate(score)
                moves= len(board)
                if state[1] == -1:
                    moves *= -1
                return (self.rollout_sim((board, center), moves, depth-1), max_value)
        else:
            return self.score_state(state)
        
    def generate(self, score):
        if (self.moveCounter - 2) % 20 == 0:
            return -1

        elif self.plusCounter >= 5:
            self.plusCounter = 0
            return 0

        else:
            r = random.random()

            if score > 750 and r < 1 / 90:
                return -2

            r -= 1 / 90

            if score > 1500 and r < 1 / 60:
                return -3

            r -= 1 / 60

            if r < 1 / 6:
                self.plusCounter = 0
                return 0

            r = random.random()

            for element in self.elements:
                if (0 < element < self.baseValue
                        and r < 1 / (len(self.elements) * 3)):
                    return element

            bound_probability = 1 / self.bound

            for i in range(1, self.bound):
                if r < i * bound_probability:
                    return self.baseValue + (i - 1)

            return self.baseValue + self.bound - 1
        
    def get_actions(board, center, moves):
        if moves < 0:
            return [-1] + list(range(abs(moves) - 1))
        elif center == -1:
            return list(range(moves-1))
        return list(range(moves))
        
         
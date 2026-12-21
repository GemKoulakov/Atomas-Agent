import random

# Atom constants
N_START_ATOMS = 6
N_MAX_ATOMS = 19
MAX_MOVES_NO_PLUS = 5
N_MOVES_NO_MINUS = 20

# Atom probabilities
PLUS_PROBABILITY = 0.1666666666666667
DARK_PLUS_PROBABILITY = 0.0111111111111111
NEUTRINO_PROBABILITY = 0.0166666666666667

# Game progression
BASE_INCREASE_MOVES = 45
BOUND_INCREASE_MOVES = 450
NEUTRINO_MIN_SCORE = 1500
DARK_PLUS_MIN_SCORE = 750
MAX_ATOM_VALUE = 125

class Atomas:
    def __init__(self):
        self.reset()

    def reset(self):
        self.score = 0
        self.movecount = 0
        self.pluscount = 0

        self.baseValue = 1
        self.bound = 3

        self.minus_flag = False

        # Generate the six starting atoms
        self.board = [
            random.randint(self.baseValue, self.baseValue + self.bound - 1)
            for _ in range(N_START_ATOMS)
        ]

        # Generate the starting center atom
        self.center = self.get_random_atom()

    def get_random_atom(self):
        self.update_counters()

        # Guarenteed Minus chance
        if (self.movecount - 2) % N_MOVES_NO_MINUS == 0:
            return -1

        # Guarenteed Plus chance
        if self.pluscount >= MAX_MOVES_NO_PLUS:
            self.pluscount = 0
            return 0

        p = random.random()

        if self.score > DARK_PLUS_MIN_SCORE:
            if p < DARK_PLUS_PROBABILITY:
                return -2

        p -= DARK_PLUS_PROBABILITY

        if self.score > NEUTRINO_MIN_SCORE:
            if p < NEUTRINO_PROBABILITY:
                return -3

        p -= NEUTRINO_PROBABILITY

        # Random Plus chance
        if p < PLUS_PROBABILITY:
            self.pluscount = 0
            return 0

        p = random.random()

        for element in self.board:
            if (
                element > 0
                and element < self.baseValue
                and p < (1.0 / (len(self.board) * 3))
            ):
                return element

        share = 1.0 / self.bound

        for i in range(1, self.bound):
            if p < i * share:
                return self.baseValue + (i - 1)

        return self.baseValue + self.bound - 1

    def update_score(self, dark_plus, left_value, middle_value, right_value, chain_length):
        if dark_plus:
            return int((left_value + right_value) / 2)

        if chain_length == 1:
            return int(((left_value + 1) * 3) / 2)

        m = 0.5 * chain_length + 1

        s = int(m * (middle_value + 1))
        b = int(2 * m * (left_value - middle_value + 1))

        if left_value < middle_value:
            return s
        else:
            return s + b

    def act(self, action):
        if action == -1:
            self.center= 0
            self.minus_flag=False
        else: 
            if self.center == -1:
                self.center = self.board.pop(action)
                self.minus_flag= True
                self.merge()
            elif self.center == -3:
                self.center = self.board[action]
            else:
                self.minus_flag=False
                self.board.insert(action, self.center)
                self.merge()
                self.center= self.get_random_atom()
        if len(self.board) >= 19:
            return False
        else:
            return True
                
    def merge(self):
        i= 0
        while i < len(self.board):
            if self.board[i] == 0:
                left_index = (i - 1) % len(self.board)
                right_index = (i + 1) % len(self.board)

                if left_index == right_index:
                    i+=1
                    continue

                left = self.board[left_index]
                right= self.board[right_index]

                if left == right and left != 0:
                    middle = left + 1
                    self.board[i]= middle

                    if left_index < right_index:
                        self.board.pop(right_index)
                        self.board.pop(left_index)
                    else:
                        self.board.pop(left_index)
                        self.board.pop(right_index)

                    x=0
                    if i > left_index:
                        x-= 1
                    if i > right_index:
                        x-= 1
                    i+=x

                    self.score += self.update_score(False, left, middle, right, 1)

                    self.chain(i)
                    i = 0
            elif self.board[i] == -2:
                left_index = (i - 1) % len(self.board)
                right_index = (i + 1) % len(self.board)

                if left_index == right_index:
                    i+=1
                    continue

                left = self.board[left_index]
                right= self.board[right_index]

                if left == 0 and right == 0:
                    middle = 4
                elif left < right:
                    middle = right + 3
                else:
                    middle = left + 3
                self.board[i]= middle

                if left_index < right_index:
                    self.board.pop(right_index)
                    self.board.pop(left_index)
                else:
                    self.board.pop(left_index)
                    self.board.pop(right_index)

                x=0
                if i > left_index:
                    x-= 1
                if i > right_index:
                    x-= 1
                i+=x

                self.score += self.update_score(True, left, middle, right, 1)

                self.chain(i)
                i = 0
            i+= 1
        
    def chain(self, i, chain_length=2):
        left_index = (i - 1) % len(self.board)
        middle_index= (i) % len(self.board)
        right_index = (i + 1) % len(self.board)
        if left_index != right_index:
            left = self.board[left_index]
            middle= self.board[middle_index]
            right= self.board[right_index]
            
            if left == right and left != 0:
                self.score += self.update_score(False, left, middle, right, chain_length)
                if left < middle:
                    middle += 1
                else:
                    middle = left + 2

                self.board[middle_index]= middle

                if left_index < right_index:
                    self.board.pop(right_index)
                    self.board.pop(left_index)
                else:
                    self.board.pop(left_index)
                    self.board.pop(right_index)

                x=0
                if i > left_index:
                    x-= 1
                if i > right_index:
                    x-= 1
                i+=x

                return self.chain(i, chain_length + 1)

    def update_counters(self):
        self.movecount+= 1
        self.pluscount+= 1

        if self.movecount % BASE_INCREASE_MOVES == 0:
            self.baseValue += 1

        if self.movecount % BOUND_INCREASE_MOVES == 0:
            self.bound += 1

    def get_moves(self):
        if self.minus_flag:
            return [-1] + list(range(len(self.board)))
        elif len(self.board) > 0:
            return list(range(len(self.board)))
        else:
            return [0]

    def __str__(self):
        return f"Board: {self.board} \nCenter: {self.center}"
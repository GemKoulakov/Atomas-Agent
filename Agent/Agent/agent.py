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


import random

from algorithms import bfs


class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.start = (1, 1)
        self.goal = (rows - 2, cols - 2)
        self.walls = set()

    def clear(self):
        self.walls.clear()
        self.start = (1, 1)
        self.goal = (self.rows - 2, self.cols - 2)

    def generate_random(self, density=0.27, max_tries=200):
        """Generate a random maze that is guaranteed to be solvable."""
        for _ in range(max_tries):
            self._fill_random(density)
            if bfs(self.rows, self.cols, self.walls, self.start, self.goal)["path"]:
                return
        # Fallback: very unlikely, but never leave the user with a blocked maze.
        self.walls.clear()
        self._add_border()

    def _add_border(self):
        for r in range(self.rows):
            self.walls.add((r, 0))
            self.walls.add((r, self.cols - 1))
        for c in range(self.cols):
            self.walls.add((0, c))
            self.walls.add((self.rows - 1, c))

    def _fill_random(self, density):
        self.walls.clear()
        protected = {self.start, self.goal}

        for r in range(self.rows):
            for c in range(self.cols):
                pos = (r, c)
                if pos not in protected and random.random() < density:
                    self.walls.add(pos)

        # Keep the outer border closed for a cleaner maze.
        self._add_border()

        self.walls.discard(self.start)
        self.walls.discard(self.goal)

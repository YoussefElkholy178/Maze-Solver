class MazeAgent:
    """
    Goal-based agent:
    - Perceives its current position, walls, and goal.
    - Selects a sequence of actions using a search algorithm.
    - Actions are Up, Down, Left, and Right.
    """
    ACTIONS = {
        (-1, 0): "Up",
        (1, 0): "Down",
        (0, -1): "Left",
        (0, 1): "Right",
    }

    def __init__(self, start, goal):
        self.start = start
        self.goal = goal

    def path_to_actions(self, path):
        if not path:
            return []
        actions = []
        for current, nxt in zip(path, path[1:]):
            delta = (nxt[0] - current[0], nxt[1] - current[1])
            actions.append(self.ACTIONS[delta])
        return actions

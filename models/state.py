class State:
    def __init__(self, name, position=None, is_final=False, is_start=False, radius=None):
        self.name = name
        self.position = position  # (x, y)
        self.is_final = is_final
        self.is_start = is_start
        self.radius = radius
        self.transitions = {}  # {symbol: [target_states]}
        
    def add_transition(self, symbol, target):
        if symbol not in self.transitions:
            self.transitions[symbol] = []
        if target not in self.transitions[symbol]:
            self.transitions[symbol].append(target)
    
    def __str__(self):
        return f"State(name={self.name}, pos={self.position}, final={self.is_final}, start={self.is_start})"
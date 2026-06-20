from models.state import State

class Automaton:
    def __init__(self, name="Automaton", type="NFA"):
        self.name = name
        self.type = type  # "NFA" or "DFA"
        self.states = {}  # name: State object
        self.alphabet = set()
        self.start_state = None
        
    def add_state(self, state):
        if state.name in self.states:
            raise ValueError(f"State {state.name} already exists")
        
        self.states[state.name] = state
        
        if state.is_start:
            self.start_state = state.name
    
    def add_transition(self, from_state, to_state, symbol):
        if from_state not in self.states:
            raise ValueError(f"State {from_state} not found")
        if to_state not in self.states:
            raise ValueError(f"State {to_state} not found")
        
        self.states[from_state].add_transition(symbol, to_state)
        if symbol != 'ε':
            self.alphabet.add(symbol)
    
    def is_dfa(self):
        """Check if automaton is a DFA"""
        for state_name, state in self.states.items():
            # Check for epsilon transitions
            if 'ε' in state.transitions:
                return False
            
            # Check for multiple transitions on same symbol
            for symbol, targets in state.transitions.items():
                if len(targets) > 1:
                    return False
            
            # Check for missing transitions (not strictly required for NFA)
            if self.type == "DFA":
                for symbol in self.alphabet:
                    if symbol not in state.transitions:
                        return False
        
        return True
    
    def __str__(self):
        result = f"{self.type}: {self.name}\n"
        result += f"Alphabet: {sorted(self.alphabet)}\n"
        result += f"Start state: {self.start_state}\n"
        result += f"Number of states: {len(self.states)}\n"
        
        # Count final states
        final_states = [name for name, state in self.states.items() if state.is_final]
        result += f"Final states: {final_states}\n\n"
        
        # List states with transitions
        result += "States and Transitions:\n"
        for name, state in sorted(self.states.items()):
            final_marker = " (F)" if state.is_final else ""
            start_marker = " (S)" if state.is_start else ""
            result += f"  {name}{start_marker}{final_marker}:\n"
            
            if state.transitions:
                for symbol, targets in sorted(state.transitions.items()):
                    result += f"    {symbol} → {', '.join(targets)}\n"
            else:
                result += f"    No transitions\n"
        
        return result
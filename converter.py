from models.automaton import Automaton, State

class NFADFAConverter:
    def __init__(self):
        pass
    
    def nfa_to_dfa(self, nfa):
        """Convert NFA to DFA using subset construction"""
        if nfa.type == "DFA":
            return nfa
        
        dfa = Automaton(name=f"DFA_of_{nfa.name}", type="DFA")
        dfa.alphabet = nfa.alphabet.copy()
        
        # Get epsilon closure function
        def epsilon_closure(states):
            closure = set(states)
            stack = list(states)
            
            while stack:
                current = stack.pop()
                state = nfa.states.get(current)
                if state:
                    epsilon_targets = state.transitions.get('ε', [])
                    for target in epsilon_targets:
                        if target not in closure:
                            closure.add(target)
                            stack.append(target)
            
            return frozenset(closure)
        
        # Start with epsilon closure of start state
        start_closure = epsilon_closure([nfa.start_state])
        dfa_state_map = {start_closure: self._set_to_name(start_closure)}
        
        # Create start state in DFA
        start_name = dfa_state_map[start_closure]
        is_final = any(nfa.states[s].is_final for s in start_closure if s in nfa.states)
        dfa.add_state(State(name=start_name, is_start=True, is_final=is_final))
        dfa.start_state = start_name
        
        unprocessed = [start_closure]
        
        while unprocessed:
            current_set = unprocessed.pop()
            current_name = dfa_state_map[current_set]
            
            for symbol in nfa.alphabet:
                # Find all states reachable with this symbol
                next_states = set()
                for nfa_state in current_set:
                    state = nfa.states.get(nfa_state)
                    if state and symbol in state.transitions:
                        next_states.update(state.transitions[symbol])
                
                if next_states:
                    # Get epsilon closure of reachable states
                    next_closure = epsilon_closure(next_states)
                    
                    if next_closure not in dfa_state_map:
                        new_name = self._set_to_name(next_closure)
                        dfa_state_map[next_closure] = new_name
                        is_final = any(nfa.states[s].is_final for s in next_closure if s in nfa.states)
                        dfa.add_state(State(name=new_name, is_final=is_final))
                        unprocessed.append(next_closure)
                    
                    # Add transition
                    dfa.add_transition(current_name, dfa_state_map[next_closure], symbol)
                else:
                    # Add transition to dead state if needed
                    dead_state = "∅"
                    if dead_state not in dfa.states:
                        dfa.add_state(State(name=dead_state, is_final=False))
                        for sym in nfa.alphabet:
                            dfa.add_transition(dead_state, dead_state, sym)
                    
                    dfa.add_transition(current_name, dead_state, symbol)
        
        # Minimize DFA
        dfa = self.minimize_dfa(dfa)
        
        return dfa
    
    def dfa_to_nfa(self, dfa):
        """Convert DFA to NFA (trivial - every DFA is an NFA)"""
        nfa = Automaton(name=f"NFA_of_{dfa.name}", type="NFA")
        
        # Copy all states
        for name, state in dfa.states.items():
            nfa.add_state(State(
                name=name,
                is_final=state.is_final,
                is_start=state.is_start
            ))
        
        # Copy all transitions
        for name, state in dfa.states.items():
            for symbol, targets in state.transitions.items():
                for target in targets:
                    nfa.add_transition(name, target, symbol)
        
        nfa.alphabet = dfa.alphabet.copy()
        nfa.start_state = dfa.start_state
        
        return nfa
    
    def minimize_dfa(self, dfa):
        """Minimize DFA using Hopcroft's algorithm"""
        # Group states by acceptance
        groups = []
        accepting = set()
        non_accepting = set()
        
        for name, state in dfa.states.items():
            if state.is_final:
                accepting.add(name)
            else:
                non_accepting.add(name)
        
        if accepting:
            groups.append(accepting)
        if non_accepting:
            groups.append(non_accepting)
        
        # Refine partitions
        changed = True
        while changed:
            changed = False
            new_groups = []
            
            for group in groups:
                if len(group) <= 1:
                    new_groups.append(group)
                    continue
                
                # Split by transition behavior
                signatures = {}
                for state in group:
                    sig = []
                    for symbol in sorted(dfa.alphabet):
                        target = next(iter(dfa.states[state].transitions.get(symbol, [])), None)
                        # Find which group contains the target
                        group_idx = -1
                        for i, g in enumerate(groups):
                            if target in g:
                                group_idx = i
                                break
                        sig.append((symbol, group_idx))
                    
                    sig_tuple = tuple(sig)
                    if sig_tuple not in signatures:
                        signatures[sig_tuple] = set()
                    signatures[sig_tuple].add(state)
                
                if len(signatures) > 1:
                    changed = True
                    for new_group in signatures.values():
                        new_groups.append(new_group)
                else:
                    new_groups.append(group)
            
            groups = new_groups
        
        # Create minimized DFA
        minimized = Automaton(name=f"Minimized_{dfa.name}", type="DFA")
        minimized.alphabet = dfa.alphabet.copy()
        
        # Map old states to new states
        state_map = {}
        for i, group in enumerate(groups):
            new_name = f"S{i}"
            
            # Check properties
            is_start = any(dfa.states[s].is_start for s in group)
            is_final = any(dfa.states[s].is_final for s in group)
            
            minimized.add_state(State(name=new_name, is_start=is_start, is_final=is_final))
            
            if is_start:
                minimized.start_state = new_name
            
            for old_state in group:
                state_map[old_state] = new_name
        
        # Add transitions
        for i, group in enumerate(groups):
            new_name = f"S{i}"
            representative = next(iter(group))
            
            for symbol in dfa.alphabet:
                targets = dfa.states[representative].transitions.get(symbol, [])
                if targets:
                    old_target = next(iter(targets))
                    new_target = state_map.get(old_target, old_target)
                    minimized.add_transition(new_name, new_target, symbol)
        
        return minimized
    
    def _set_to_name(self, state_set):
        """Convert set of states to DFA state name"""
        if not state_set:
            return "∅"
        sorted_states = sorted(state_set)
        return "{" + ",".join(sorted_states) + "}"
    
    def simulate(self, automaton, input_string):
        """Simulate automaton on input string"""
        if automaton.type == "DFA":
            return self._simulate_dfa(automaton, input_string)
        else:
            return self._simulate_nfa(automaton, input_string)
    
    def _simulate_dfa(self, dfa, input_string):
        """Simulate DFA"""
        current = dfa.start_state
        
        for symbol in input_string:
            if symbol not in dfa.alphabet:
                return False
            
            next_states = dfa.states[current].transitions.get(symbol, [])
            if not next_states:
                return False
            
            current = next_states[0]
        
        return dfa.states[current].is_final
    
    def _simulate_nfa(self, nfa, input_string):
        """Simulate NFA with epsilon transitions"""
        # Get epsilon closure
        def epsilon_closure(states):
            closure = set(states)
            stack = list(states)
            
            while stack:
                current = stack.pop()
                state = nfa.states.get(current)
                if state:
                    epsilon_targets = state.transitions.get('ε', [])
                    for target in epsilon_targets:
                        if target not in closure:
                            closure.add(target)
                            stack.append(target)
            
            return closure
        
        current_states = epsilon_closure([nfa.start_state])
        
        for symbol in input_string:
            next_states = set()
            
            for state in current_states:
                state_obj = nfa.states.get(state)
                if state_obj and symbol in state_obj.transitions:
                    next_states.update(state_obj.transitions[symbol])
            
            if not next_states:
                return False
            
            current_states = epsilon_closure(next_states)
        
        # Check if any current state is accepting
        return any(nfa.states[s].is_final for s in current_states if s in nfa.states)
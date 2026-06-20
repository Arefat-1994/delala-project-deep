from models.automaton import Automaton, State

class AutomataParser:
    def __init__(self):
        pass
    
    def parse_detected_data(self, detected_data):
        """Parse detected data into Automaton object"""
        automaton = Automaton(name="Detected_Automaton", type="NFA")
        
        # Create states
        for state_name, state_info in detected_data['states'].items():
            state = State(
                name=state_name,
                position=state_info.get('position'),
                is_final=state_info.get('is_final', False),
                is_start=state_info.get('is_start', False),
                radius=state_info.get('radius')
            )
            automaton.add_state(state)
        
        # Add transitions
        for transition in detected_data['transitions']:
            automaton.add_transition(
                transition['from'],
                transition['to'],
                transition['label']
            )
        
        # Add self-loops
        for self_loop in detected_data['self_loops']:
            automaton.add_transition(
                self_loop['state'],
                self_loop['state'],
                self_loop['label']
            )
        
        # Determine if it's DFA or NFA
        automaton.type = "DFA" if automaton.is_dfa() else "NFA"
        
        return automaton
    
    def parse_from_text_description(self, text):
        """Parse automaton from text description"""
        lines = text.strip().split('\n')
        automaton = Automaton(name="Text_Automaton")
        
        state_section = False
        transition_section = False
        
        for line in lines:
            line = line.strip().lower()
            
            if line.startswith('states:'):
                state_section = True
                transition_section = False
                states = line[7:].strip().split(',')
                for state in states:
                    state = state.strip()
                    if state:
                        automaton.add_state(State(name=state))
            
            elif line.startswith('start:'):
                start_state = line[6:].strip()
                if start_state in automaton.states:
                    automaton.states[start_state].is_start = True
                    automaton.start_state = start_state
            
            elif line.startswith('final:'):
                final_states = line[6:].strip().split(',')
                for state in final_states:
                    state = state.strip()
                    if state in automaton.states:
                        automaton.states[state].is_final = True
            
            elif line.startswith('alphabet:'):
                alphabet = line[9:].strip().split(',')
                for symbol in alphabet:
                    symbol = symbol.strip()
                    if symbol:
                        automaton.alphabet.add(symbol)
            
            elif line.startswith('transitions:'):
                state_section = False
                transition_section = True
            
            elif transition_section and '->' in line:
                parts = line.split('->')
                left = parts[0].strip()
                right = parts[1].strip()
                
                # Handle labels
                if ',' in left:
                    state_from, label = left.split(',')
                    state_from = state_from.strip()
                    label = label.strip()
                    state_to = right.strip()
                elif '[' in right:
                    state_to, label_part = right.split('[')
                    state_to = state_to.strip()
                    label = label_part.replace('[', '').replace(']', '').strip()
                else:
                    state_from = left.strip()
                    state_to = right.strip()
                    label = 'ε'
                
                automaton.add_transition(state_from, state_to, label)
        
        automaton.type = "DFA" if automaton.is_dfa() else "NFA"
        
        return automaton
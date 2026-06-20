# main_no_deps.py
import cv2
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Arc
import matplotlib.patches as mpatches
import json
import os

class NoDepAutomaton:
    """Automaton system with NO external dependencies (no Tesseract, no Graphviz)"""
    
    def __init__(self, name="Automaton"):
        self.name = name
        self.states = {}
        self.transitions = []
        self.alphabet = set()
        self.start_state = None
        
    def add_state(self, name, x, y, is_final=False, is_start=False):
        self.states[name] = {
            'x': x, 'y': y,
            'is_final': is_final,
            'is_start': is_start,
            'transitions': {}
        }
        if is_start:
            self.start_state = name
    
    def add_transition(self, from_state, to_state, label='ε'):
        if from_state not in self.states or to_state not in self.states:
            print(f"Error: State {from_state} or {to_state} not found")
            return
            
        self.transitions.append({
            'from': from_state,
            'to': to_state,
            'label': label
        })
        
        # Add to state's transition list
        if label not in self.states[from_state]['transitions']:
            self.states[from_state]['transitions'][label] = []
        self.states[from_state]['transitions'][label].append(to_state)
        
        if label != 'ε':
            self.alphabet.add(label)
    
    def draw_automaton(self, filename="automaton"):
        """Draw automaton using matplotlib (no Graphviz)"""
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Draw states
        for name, state in self.states.items():
            x, y = state['x'], state['y']
            
            # Draw state circle
            circle_radius = 0.8
            
            if state['is_final']:
                # Double circle for final state
                outer = Circle((x, y), circle_radius, 
                              fill=False, color='black', linewidth=2)
                inner = Circle((x, y), circle_radius * 0.7, 
                              fill=False, color='black', linewidth=2)
                ax.add_patch(outer)
                ax.add_patch(inner)
                fill_color = 'lightcoral' if state['is_start'] else 'lightyellow'
            else:
                circle = Circle((x, y), circle_radius, 
                               fill=True, 
                               facecolor='lightblue' if state['is_start'] else 'lightgray',
                               edgecolor='black', linewidth=2)
                ax.add_patch(circle)
            
            # Draw state name
            ax.text(x, y, name, ha='center', va='center', 
                   fontsize=14, fontweight='bold')
            
            # Draw start arrow
            if state['is_start']:
                ax.annotate('', xy=(x - circle_radius*1.5, y), 
                           xytext=(x - circle_radius*3, y),
                           arrowprops=dict(arrowstyle='->', 
                                         lw=3, color='blue'))
        
        # Draw transitions
        for trans in self.transitions:
            from_state = self.states[trans['from']]
            to_state = self.states[trans['to']]
            label = trans['label']
            
            x1, y1 = from_state['x'], from_state['y']
            x2, y2 = to_state['x'], to_state['y']
            
            if trans['from'] == trans['to']:
                # Self-loop
                self.draw_self_loop(ax, x1, y1, label)
            else:
                # Regular transition
                self.draw_arrow(ax, x1, y1, x2, y2, label)
        
        # Set plot limits
        all_x = [state['x'] for state in self.states.values()]
        all_y = [state['y'] for state in self.states.values()]
        
        x_min, x_max = min(all_x), max(all_x)
        y_min, y_max = min(all_y), max(all_y)
        
        ax.set_xlim(x_min - 5, x_max + 5)
        ax.set_ylim(y_min - 5, y_max + 5)
        ax.set_aspect('equal')
        ax.axis('off')
        
        plt.title(f"{self.name}", fontsize=18, fontweight='bold')
        plt.tight_layout()
        
        # Save figure
        os.makedirs('outputs', exist_ok=True)
        plt.savefig(f'outputs/{filename}.png', dpi=300, bbox_inches='tight')
        plt.savefig(f'outputs/{filename}.pdf', bbox_inches='tight')
        plt.show()
        
        print(f"Saved visualization to: outputs/{filename}.png")
    
    def draw_arrow(self, ax, x1, y1, x2, y2, label):
        """Draw an arrow between two points"""
        # Calculate direction
        dx = x2 - x1
        dy = y2 - y1
        dist = np.sqrt(dx*dx + dy*dy)
        
        if dist == 0:
            return
        
        # Adjust start and end to avoid overlapping with circles
        adjust = 0.85
        start_x = x1 + (dx / dist) * adjust
        start_y = y1 + (dy / dist) * adjust
        end_x = x2 - (dx / dist) * adjust
        end_y = y2 - (dy / dist) * adjust
        
        # Draw arrow
        ax.annotate('', xy=(end_x, end_y), xytext=(start_x, start_y),
                   arrowprops=dict(arrowstyle='->', 
                                 lw=2, 
                                 color='darkgreen',
                                 shrinkA=5, shrinkB=5))
        
        # Draw label
        mid_x = (start_x + end_x) / 2
        mid_y = (start_y + end_y) / 2
        
        # Offset label perpendicular to arrow
        offset = 0.3
        label_x = mid_x - (dy / dist) * offset
        label_y = mid_y + (dx / dist) * offset
        
        ax.text(label_x, label_y, label, 
               ha='center', va='center',
               fontsize=12, 
               bbox=dict(boxstyle='round,pad=0.3', 
                        facecolor='white', 
                        alpha=0.8))
    
    def draw_self_loop(self, ax, x, y, label):
        """Draw a self-loop arrow"""
        # Create a loop from the state to itself
        radius = 1.2
        start_angle = 45
        end_angle = 315
        
        # Draw arc
        arc = Arc((x, y), radius*2, radius*2, 
                 angle=0, 
                 theta1=start_angle, 
                 theta2=end_angle,
                 color='darkred', 
                 lw=2)
        ax.add_patch(arc)
        
        # Draw arrow head
        angle_rad = np.radians(end_angle - 10)
        arrow_x = x + radius * np.cos(angle_rad)
        arrow_y = y + radius * np.sin(angle_rad)
        
        angle_prev = np.radians(end_angle - 20)
        prev_x = x + radius * np.cos(angle_prev)
        prev_y = y + radius * np.sin(angle_prev)
        
        ax.annotate('', xy=(arrow_x, arrow_y), 
                   xytext=(prev_x, prev_y),
                   arrowprops=dict(arrowstyle='->', 
                                 lw=2, 
                                 color='darkred'))
        
        # Draw label
        label_angle = np.radians(180)
        label_x = x + radius * 1.3 * np.cos(label_angle)
        label_y = y + radius * 1.3 * np.sin(label_angle)
        
        ax.text(label_x, label_y, label, 
               ha='center', va='center',
               fontsize=12,
               bbox=dict(boxstyle='round,pad=0.3', 
                        facecolor='white', 
                        alpha=0.8))
    
    def nfa_to_dfa(self):
        """Convert NFA to DFA using subset construction"""
        print(f"Converting NFA '{self.name}' to DFA...")
        
        dfa = NoDepAutomaton(name=f"DFA_of_{self.name}")
        
        # Get epsilon closure function
        def epsilon_closure(state_set):
            closure = set(state_set)
            stack = list(state_set)
            
            while stack:
                current = stack.pop()
                # Check for epsilon transitions
                if 'ε' in self.states[current]['transitions']:
                    for target in self.states[current]['transitions']['ε']:
                        if target not in closure:
                            closure.add(target)
                            stack.append(target)
            
            return frozenset(closure)
        
        # Start with epsilon closure of start state
        start_set = epsilon_closure([self.start_state])
        dfa_state_map = {start_set: self.set_to_name(start_set)}
        
        # Create DFA start state
        dfa_start_name = dfa_state_map[start_set]
        is_final = any(self.states[s]['is_final'] for s in start_set)
        
        # Position states in a grid for visualization
        grid_positions = {}
        row, col = 0, 0
        
        # Add start state
        grid_positions[start_set] = (col * 8, row * 8)
        dfa.add_state(dfa_start_name, 
                     col * 8, row * 8,
                     is_final=is_final, 
                     is_start=True)
        
        unprocessed = [start_set]
        processed = set()
        
        while unprocessed:
            current_set = unprocessed.pop()
            
            if current_set in processed:
                continue
            processed.add(current_set)
            
            current_name = dfa_state_map[current_set]
            
            # For each symbol in alphabet
            for symbol in self.alphabet:
                if symbol == 'ε':
                    continue
                
                # Find all states reachable with this symbol
                next_states = set()
                for nfa_state in current_set:
                    if symbol in self.states[nfa_state]['transitions']:
                        next_states.update(self.states[nfa_state]['transitions'][symbol])
                
                if next_states:
                    # Get epsilon closure
                    next_closure = epsilon_closure(next_states)
                    
                    if next_closure not in dfa_state_map:
                        # New DFA state
                        col += 1
                        if col > 3:
                            col = 0
                            row += 1
                        
                        new_name = self.set_to_name(next_closure)
                        dfa_state_map[next_closure] = new_name
                        grid_positions[next_closure] = (col * 8, row * 8)
                        
                        is_final = any(self.states[s]['is_final'] for s in next_closure)
                        dfa.add_state(new_name, 
                                     col * 8, row * 8,
                                     is_final=is_final)
                        
                        unprocessed.append(next_closure)
                    
                    # Add transition
                    dfa.add_transition(current_name, 
                                      dfa_state_map[next_closure], 
                                      symbol)
        
        print(f"DFA created with {len(dfa.states)} states")
        return dfa
    
    def set_to_name(self, state_set):
        """Convert set of states to a DFA state name"""
        if not state_set:
            return "∅"
        sorted_states = sorted(state_set)
        return "{" + ",".join(sorted_states) + "}"
    
    def save_to_json(self, filename):
        """Save automaton to JSON file"""
        data = {
            'name': self.name,
            'states': self.states,
            'transitions': self.transitions,
            'alphabet': list(self.alphabet),
            'start_state': self.start_state
        }
        
        os.makedirs('outputs', exist_ok=True)
        with open(f'outputs/{filename}', 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Saved to outputs/{filename}")
    
    @classmethod
    def load_from_json(cls, filename):
        """Load automaton from JSON file"""
        with open(filename, 'r') as f:
            data = json.load(f)
        
        automaton = cls(data['name'])
        automaton.states = data['states']
        automaton.transitions = data['transitions']
        automaton.alphabet = set(data['alphabet'])
        automaton.start_state = data['start_state']
        
        return automaton

def create_example_nfa():
    """Create an example NFA"""
    nfa = NoDepAutomaton("Example_NFA")
    
    # Add states in a triangular layout
    nfa.add_state("q0", 2, 10, is_start=True)
    nfa.add_state("q1", 10, 2)
    nfa.add_state("q2", 10, 10)
    nfa.add_state("q3", 10, 18, is_final=True)
    
    # Add transitions
    nfa.add_transition("q0", "q1", "a")
    nfa.add_transition("q0", "q2", "b")
    nfa.add_transition("q1", "q3", "a")
    nfa.add_transition("q2", "q3", "b")
    nfa.add_transition("q0", "q0", "a,b")  # Self-loop
    nfa.add_transition("q1", "q2", "ε")    # Epsilon transition
    
    return nfa

def main():
    print("=" * 60)
    print("NO-DEPENDENCY FA CONVERTER")
    print("=" * 60)
    print("No Tesseract, No Graphviz, No System Installations Needed!")
    
    # Create example NFA
    print("\n1. Creating example NFA...")
    nfa = create_example_nfa()
    print(f"   Created NFA with {len(nfa.states)} states")
    print(f"   Alphabet: {nfa.alphabet}")
    
    # Visualize NFA
    print("\n2. Visualizing NFA...")
    nfa.draw_automaton("nfa")
    nfa.save_to_json("nfa.json")
    
    # Convert to DFA
    print("\n3. Converting NFA to DFA...")
    dfa = nfa.nfa_to_dfa()
    
    # Visualize DFA
    print("\n4. Visualizing DFA...")
    dfa.draw_automaton("dfa")
    dfa.save_to_json("dfa.json")
    
    # Create comparison
    print("\n5. Creating comparison visualization...")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # Simple visual comparison
    ax1.text(0.5, 0.5, f"NFA: {len(nfa.states)} states\n{len(nfa.transitions)} transitions", 
             ha='center', va='center', fontsize=14)
    ax1.set_title("NFA", fontsize=16)
    ax1.axis('off')
    
    ax2.text(0.5, 0.5, f"DFA: {len(dfa.states)} states\n{len(dfa.transitions)} transitions", 
             ha='center', va='center', fontsize=14)
    ax2.set_title("DFA (Converted)", fontsize=16)
    ax2.axis('off')
    
    plt.tight_layout()
    plt.savefig('outputs/comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("\n" + "=" * 60)
    print("ALL FILES GENERATED:")
    print("  outputs/nfa.png        - NFA visualization")
    print("  outputs/nfa.pdf        - NFA PDF")
    print("  outputs/nfa.json       - NFA data")
    print("  outputs/dfa.png        - DFA visualization")
    print("  outputs/dfa.pdf        - DFA PDF")
    print("  outputs/dfa.json       - DFA data")
    print("  outputs/comparison.png - NFA vs DFA comparison")
    print("=" * 60)
    
    # Interactive menu
    while True:
        print("\nOptions:")
        print("  1. Create new NFA")
        print("  2. Load NFA from file")
        print("  3. Convert loaded NFA to DFA")
        print("  4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            nfa = create_example_nfa()
            nfa.draw_automaton("custom_nfa")
            print("New NFA created and visualized.")
            
        elif choice == '2':
            try:
                nfa = NoDepAutomaton.load_from_json("outputs/nfa.json")
                print("NFA loaded successfully.")
                nfa.draw_automaton("loaded_nfa")
            except:
                print("Error loading file.")
                
        elif choice == '3':
            if 'nfa' in locals():
                dfa = nfa.nfa_to_dfa()
                dfa.draw_automaton("converted_dfa")
                print("DFA created and visualized.")
            else:
                print("No NFA loaded. Create or load one first.")
                
        elif choice == '4':
            print("Goodbye!")
            break

if __name__ == "__main__":
    # Create outputs directory
    os.makedirs('outputs', exist_ok=True)
    main()
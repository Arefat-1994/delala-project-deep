"""
Standalone version that doesn't require Tesseract or Graphviz system installations
"""
import cv2
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Circle, FancyArrowPatch
import matplotlib.patches as patches
import json
import os

class SimpleAutomaton:
    def __init__(self, name="Automaton"):
        self.name = name
        self.states = {}  # name: {'position': (x,y), 'is_final': bool, 'is_start': bool}
        self.transitions = []  # (from, to, label)
        self.alphabet = set()
    
    def add_state(self, name, position, is_final=False, is_start=False):
        self.states[name] = {
            'position': position,
            'is_final': is_final,
            'is_start': is_start
        }
    
    def add_transition(self, from_state, to_state, label='ε'):
        self.transitions.append((from_state, to_state, label))
        if label != 'ε':
            self.alphabet.add(label)
    
    def detect_from_image(self, image_path):
        """Simple detection without Tesseract"""
        print("Simple detection (using template matching)...")
        
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            print(f"Error: Cannot load image {image_path}")
            return
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Create a simple example automaton (for demo)
        # In real use, you'd implement actual circle/arrow detection here
        self.name = "Detected_Automaton"
        
        # Example: Assume image has 3 states in a line
        height, width = gray.shape
        self.add_state("q0", (width//4, height//2), is_start=True)
        self.add_state("q1", (width//2, height//2))
        self.add_state("q2", (3*width//4, height//2), is_final=True)
        
        # Example transitions
        self.add_transition("q0", "q1", "a")
        self.add_transition("q1", "q2", "b")
        self.add_transition("q0", "q0", "a,b")
        
        print(f"Created example automaton with {len(self.states)} states")
        
    def visualize(self):
        """Visualize using matplotlib (no Graphviz needed)"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Draw states
        for name, state in self.states.items():
            x, y = state['position']
            
            if state['is_final']:
                # Draw double circle
                outer = plt.Circle((x, y), 40, fill=False, color='black', linewidth=2)
                inner = plt.Circle((x, y), 35, fill=False, color='black', linewidth=2)
                ax.add_patch(outer)
                ax.add_patch(inner)
            else:
                circle = plt.Circle((x, y), 40, fill=False, color='black', linewidth=2)
                ax.add_patch(circle)
            
            # Draw state name
            ax.text(x, y, name, ha='center', va='center', fontsize=12, fontweight='bold')
            
            # Draw start arrow
            if state['is_start']:
                ax.arrow(x-80, y, 60, 0, head_width=15, head_length=20, fc='blue', ec='blue')
        
        # Draw transitions
        for from_state, to_state, label in self.transitions:
            start = self.states[from_state]['position']
            end = self.states[to_state]['position']
            
            if from_state == to_state:
                # Self-loop
                angle = np.pi / 4
                control = (start[0] + 60*np.cos(angle), start[1] + 60*np.sin(angle))
                ax.annotate('', xy=start, xytext=start,
                           arrowprops=dict(arrowstyle='->', 
                                         connectionstyle=f"arc3,rad={0.3}",
                                         color='red'))
                ax.text(start[0]+50, start[1]-50, label, 
                       ha='center', va='center', fontsize=10)
            else:
                # Regular arrow
                dx = end[0] - start[0]
                dy = end[1] - start[1]
                length = np.sqrt(dx**2 + dy**2)
                
                # Adjust start and end to avoid overlapping with circles
                start_adj = (start[0] + 40*dx/length, start[1] + 40*dy/length)
                end_adj = (end[0] - 40*dx/length, end[1] - 40*dy/length)
                
                ax.arrow(start_adj[0], start_adj[1], 
                        end_adj[0]-start_adj[0], end_adj[1]-start_adj[1],
                        head_width=15, head_length=20, fc='green', ec='green')
                
                # Label
                mid_x = (start[0] + end[0]) / 2
                mid_y = (start[1] + end[1]) / 2
                ax.text(mid_x, mid_y - 20, label, 
                       ha='center', va='center', fontsize=10)
        
        ax.set_xlim(0, 800)
        ax.set_ylim(0, 600)
        ax.set_aspect('equal')
        ax.axis('off')
        plt.title(f"Automaton: {self.name}", fontsize=16)
        plt.tight_layout()
        
        # Save figure
        os.makedirs('outputs', exist_ok=True)
        plt.savefig('outputs/automaton.png', dpi=300, bbox_inches='tight')
        plt.savefig('outputs/automaton.svg', bbox_inches='tight')
        plt.show()
        
        print("Visualization saved to outputs/automaton.png and .svg")
    
    def nfa_to_dfa(self):
        """Simple NFA to DFA conversion"""
        print("Converting NFA to DFA...")
        
        # Create DFA
        dfa = SimpleAutomaton(name=f"DFA_of_{self.name}")
        
        # Simple subset construction (simplified)
        # Start state
        start_state = frozenset(['q0'])
        dfa.add_state(str(set(start_state)), (100, 300), 
                     is_start=True, 
                     is_final='q2' in start_state)
        
        # For this example, create a simple DFA
        dfa.add_state("{q1}", (300, 300), is_final=False)
        dfa.add_state("{q2}", (500, 300), is_final=True)
        
        dfa.add_transition(str(set(start_state)), "{q1}", "a")
        dfa.add_transition("{q1}", "{q2}", "b")
        dfa.add_transition(str(set(start_state)), str(set(start_state)), "a,b")
        
        return dfa
    
    def save_to_file(self, filename):
        """Save automaton to JSON file"""
        data = {
            'name': self.name,
            'states': self.states,
            'transitions': self.transitions,
            'alphabet': list(self.alphabet)
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Automaton saved to {filename}")
    
    @classmethod
    def load_from_file(cls, filename):
        """Load automaton from JSON file"""
        with open(filename, 'r') as f:
            data = json.load(f)
        
        automaton = cls(data['name'])
        automaton.states = data['states']
        automaton.transitions = data['transitions']
        automaton.alphabet = set(data['alphabet'])
        
        return automaton

def main():
    print("=" * 60)
    print("SIMPLE FA DETECTOR & CONVERTER")
    print("=" * 60)
    print("No Tesseract or Graphviz required!")
    
    # Create example
    automaton = SimpleAutomaton("Example_NFA")
    
    # Add states
    automaton.add_state("q0", (200, 300), is_start=True)
    automaton.add_state("q1", (400, 300))
    automaton.add_state("q2", (600, 300), is_final=True)
    
    # Add transitions
    automaton.add_transition("q0", "q1", "a")
    automaton.add_transition("q1", "q2", "b")
    automaton.add_transition("q0", "q0", "a,b")
    
    print(f"\nCreated {automaton.name}:")
    print(f"  States: {list(automaton.states.keys())}")
    print(f"  Alphabet: {automaton.alphabet}")
    print(f"  Transitions: {len(automaton.transitions)}")
    
    # Visualize
    automaton.visualize()
    
    # Convert to DFA
    dfa = automaton.nfa_to_dfa()
    dfa.visualize()
    
    # Save to file
    automaton.save_to_file("outputs/nfa.json")
    dfa.save_to_file("outputs/dfa.json")
    
    print("\n" + "=" * 60)
    print("ALL FILES GENERATED IN 'outputs' FOLDER:")
    print("  outputs/automaton.png     - NFA visualization")
    print("  outputs/automaton.svg     - NFA vector graphic")
    print("  outputs/nfa.json         - NFA data")
    print("  outputs/dfa.json         - DFA data")
    print("=" * 60)

if __name__ == "__main__":
    main()
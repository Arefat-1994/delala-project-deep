from graphviz import Digraph
import matplotlib.pyplot as plt
import networkx as nx

class AutomataVisualizer:
    def __init__(self):
        pass
    
    def automaton_to_dot(self, automaton, filename="automaton"):
        """Convert automaton to DOT format"""
        if automaton.type == "DFA":
            dot = Digraph(comment=f'DFA: {automaton.name}')
        else:
            dot = Digraph(comment=f'NFA: {automaton.name}')
        
        # Graph attributes
        dot.attr(rankdir='LR', size='8,5')
        dot.attr('node', shape='circle', fontname='Arial')
        
        # Add invisible start node
        dot.node('start', shape='point', style='invis')
        
        # Add states
        for name, state in automaton.states.items():
            node_attrs = {}
            
            if state.is_final:
                node_attrs['shape'] = 'doublecircle'
            else:
                node_attrs['shape'] = 'circle'
            
            if state.is_start:
                node_attrs['style'] = 'filled'
                node_attrs['fillcolor'] = 'lightblue'
            
            dot.node(name, **node_attrs)
            
            # Add start arrow
            if state.is_start:
                dot.edge('start', name)
        
        # Add transitions
        for name, state in automaton.states.items():
            for symbol, targets in state.transitions.items():
                for target in targets:
                    if symbol == 'ε':
                        dot.edge(name, target, label='ε', style='dashed')
                    else:
                        dot.edge(name, target, label=symbol)
        
        # Save files
        dot_file = f"outputs/{filename}.dot"
        dot.render(f"outputs/{filename}", view=False, format='png')
        dot.render(f"outputs/{filename}", view=False, format='svg')
        dot.render(f"outputs/{filename}", view=False, format='pdf')
        
        print(f"Generated files:")
        print(f"  outputs/{filename}.dot")
        print(f"  outputs/{filename}.png")
        print(f"  outputs/{filename}.svg")
        print(f"  outputs/{filename}.pdf")
        
        return dot
    
    def visualize_comparison(self, original, converted):
        """Create side-by-side comparison"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # Original automaton
        G1 = nx.DiGraph()
        for name in original.states:
            G1.add_node(name)
        for name, state in original.states.items():
            for symbol, targets in state.transitions.items():
                for target in targets:
                    G1.add_edge(name, target, label=symbol)
        
        pos1 = nx.spring_layout(G1, seed=42)
        
        # Converted automaton
        G2 = nx.DiGraph()
        for name in converted.states:
            G2.add_node(name)
        for name, state in converted.states.items():
            for symbol, targets in state.transitions.items():
                for target in targets:
                    G2.add_edge(name, target, label=symbol)
        
        pos2 = nx.spring_layout(G2, seed=42)
        
        # Draw original
        node_colors1 = ['lightblue' if original.states[n].is_start else 
                       'lightcoral' if original.states[n].is_final else 
                       'lightgray' for n in G1.nodes()]
        
        nx.draw_networkx_nodes(G1, pos1, node_color=node_colors1, 
                              node_size=1000, ax=ax1)
        nx.draw_networkx_labels(G1, pos1, ax=ax1)
        
        # Draw edges with labels
        edge_labels1 = nx.get_edge_attributes(G1, 'label')
        nx.draw_networkx_edges(G1, pos1, ax=ax1, arrowstyle='->', arrowsize=20)
        nx.draw_networkx_edge_labels(G1, pos1, edge_labels=edge_labels1, ax=ax1)
        
        ax1.set_title(f"Original ({original.type})", fontsize=14, fontweight='bold')
        ax1.axis('off')
        
        # Draw converted
        node_colors2 = ['lightblue' if converted.states[n].is_start else 
                       'lightcoral' if converted.states[n].is_final else 
                       'lightgray' for n in G2.nodes()]
        
        nx.draw_networkx_nodes(G2, pos2, node_color=node_colors2, 
                              node_size=1000, ax=ax2)
        nx.draw_networkx_labels(G2, pos2, ax=ax2)
        
        # Draw edges with labels
        edge_labels2 = nx.get_edge_attributes(G2, 'label')
        nx.draw_networkx_edges(G2, pos2, ax=ax2, arrowstyle='->', arrowsize=20)
        nx.draw_networkx_edge_labels(G2, pos2, edge_labels=edge_labels2, ax=ax2)
        
        ax2.set_title(f"Converted ({converted.type})", fontsize=14, fontweight='bold')
        ax2.axis('off')
        
        plt.tight_layout()
        plt.savefig('outputs/comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("Comparison visualization saved to: outputs/comparison.png")
    
    def generate_report(self, original, converted, test_strings=None):
        """Generate detailed conversion report"""
        from converter import NFADFAConverter
        
        converter = NFADFAConverter()
        report = []
        
        report.append("=" * 70)
        report.append("FINITE AUTOMATA CONVERSION REPORT")
        report.append("=" * 70)
        
        # Original automaton
        report.append("\nORIGINAL AUTOMATON:")
        report.append(f"  Type: {original.type}")
        report.append(f"  Name: {original.name}")
        report.append(f"  States: {len(original.states)}")
        report.append(f"  Start State: {original.start_state}")
        
        final_states = [name for name, state in original.states.items() if state.is_final]
        report.append(f"  Final States: {final_states}")
        report.append(f"  Alphabet: {sorted(original.alphabet)}")
        
        # Converted automaton
        report.append("\nCONVERTED AUTOMATON:")
        report.append(f"  Type: {converted.type}")
        report.append(f"  Name: {converted.name}")
        report.append(f"  States: {len(converted.states)}")
        report.append(f"  Start State: {converted.start_state}")
        
        final_states = [name for name, state in converted.states.items() if state.is_final]
        report.append(f"  Final States: {final_states}")
        report.append(f"  Alphabet: {sorted(converted.alphabet)}")
        
        # State mapping (for NFA to DFA)
        if original.type == "NFA" and converted.type == "DFA":
            report.append("\nSTATE MAPPING (NFA → DFA):")
            for dfa_state in sorted(converted.states.keys()):
                if dfa_state.startswith('{'):
                    report.append(f"  {dfa_state} ← {dfa_state[1:-1]}")
        
        # Simulation results
        if test_strings:
            report.append("\nSIMULATION RESULTS:")
            report.append("  Input       | Original | Converted | Match")
            report.append("  " + "-" * 45)
            
            for test_str in test_strings:
                orig_result = converter.simulate(original, test_str)
                conv_result = converter.simulate(converted, test_str)
                match = "✓" if orig_result == conv_result else "✗"
                
                report.append(f"  {test_str:10} | {str(orig_result):^8} | {str(conv_result):^9} | {match}")
        
        report.append("\n" + "=" * 70)
        
        # Save report
        report_text = "\n".join(report)
        with open('outputs/conversion_report.txt', 'w') as f:
            f.write(report_text)
        
        print(report_text)
        
        return report_text
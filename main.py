import os
import sys
from state_detector import StateDetector
from automata_parser import AutomataParser
from converter import NFADFAConverter
from visualizer import AutomataVisualizer

class FAConverterApp:
    def __init__(self):
        self.detector = StateDetector()
        self.parser = AutomataParser()
        self.converter = NFADFAConverter()
        self.visualizer = AutomataVisualizer()
        
        # Create output directories
        os.makedirs('outputs', exist_ok=True)
        os.makedirs('examples', exist_ok=True)
    
    def detect_from_image(self, image_path):
        """Detect automaton from image"""
        print("\n" + "=" * 60)
        print("AUTOMATON DETECTION FROM IMAGE")
        print("=" * 60)
        
        if not os.path.exists(image_path):
            print(f"Error: Image not found: {image_path}")
            return None
        
        try:
            # Detect automaton elements
            detected_data = self.detector.detect_automaton(image_path)
            
            # Parse to automaton object
            automaton = self.parser.parse_detected_data(detected_data)
            
            print("\n" + "=" * 60)
            print("DETECTED AUTOMATON")
            print("=" * 60)
            print(automaton)
            
            return automaton
            
        except Exception as e:
            print(f"Error during detection: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def convert_automaton(self, automaton, to_dfa=True):
        """Convert automaton between NFA and DFA"""
        print("\n" + "=" * 60)
        print(f"CONVERTING {automaton.type} TO {'DFA' if to_dfa else 'NFA'}")
        print("=" * 60)
        
        if to_dfa:
            if automaton.type == "DFA":
                print("Automaton is already a DFA!")
                return automaton
            
            converted = self.converter.nfa_to_dfa(automaton)
            print(f"✓ NFA → DFA conversion complete!")
            print(f"  Original states: {len(automaton.states)}")
            print(f"  Converted states: {len(converted.states)}")
        else:
            converted = self.converter.dfa_to_nfa(automaton)
            print(f"✓ DFA → NFA conversion complete!")
            print(f"  States: {len(converted.states)} (same as original)")
        
        return converted
    
    def visualize_automaton(self, automaton, prefix="automaton"):
        """Visualize automaton"""
        print(f"\nGenerating visualizations for {automaton.name}...")
        
        # Generate DOT files and images
        self.visualizer.automaton_to_dot(automaton, prefix)
        
        print(f"✓ Visualizations generated in outputs/ directory")
    
    def test_conversion(self, automaton, converted):
        """Test the conversion with sample strings"""
        print("\n" + "=" * 60)
        print("TESTING CONVERSION")
        print("=" * 60)
        
        # Generate test strings
        test_strings = self.generate_test_strings(automaton.alphabet, max_length=3)
        
        print(f"Testing {len(test_strings)} strings...")
        
        results = []
        for test_str in test_strings:
            orig_result = self.converter.simulate(automaton, test_str)
            conv_result = self.converter.simulate(converted, test_str)
            
            if orig_result != conv_result:
                print(f"✗ Mismatch for '{test_str}': Original={orig_result}, Converted={conv_result}")
                results.append(False)
            else:
                results.append(True)
        
        all_match = all(results)
        if all_match:
            print(f"✓ All {len(test_strings)} tests passed!")
        else:
            mismatches = results.count(False)
            print(f"✗ {mismatches} mismatches found!")
        
        return all_match
    
    def generate_test_strings(self, alphabet, max_length=3):
        """Generate test strings from alphabet"""
        import itertools
        
        test_strings = []
        for length in range(max_length + 1):
            for combo in itertools.product(sorted(alphabet), repeat=length):
                test_strings.append(''.join(combo))
        
        return test_strings
    
    def create_example_image(self):
        """Create a sample automaton image for testing"""
        import cv2
        import numpy as np
        
        # Create blank image
        img = np.ones((600, 800, 3), dtype=np.uint8) * 255
        
        # Draw a simple NFA
        # State q0 (start)
        cv2.circle(img, (200, 300), 40, (0, 0, 0), 2)
        cv2.putText(img, "q0", (185, 305), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        # Start arrow to q0
        cv2.arrowedLine(img, (100, 300), (160, 300), (0, 0, 0), 2, tipLength=0.3)
        
        # State q1
        cv2.circle(img, (400, 300), 40, (0, 0, 0), 2)
        cv2.putText(img, "q1", (385, 305), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        # State q2 (final - double circle)
        cv2.circle(img, (600, 300), 40, (0, 0, 0), 2)
        cv2.circle(img, (600, 300), 30, (0, 0, 0), 2)
        cv2.putText(img, "q2", (585, 305), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        # Transitions
        cv2.arrowedLine(img, (240, 300), (360, 300), (0, 0, 0), 2, tipLength=0.2)
        cv2.putText(img, "a", (300, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        cv2.arrowedLine(img, (440, 300), (560, 300), (0, 0, 0), 2, tipLength=0.2)
        cv2.putText(img, "b", (500, 280), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Self-loop on q0
        cv2.ellipse(img, (200, 240), (30, 30), 0, 0, 360, (0, 0, 0), 2)
        cv2.arrowedLine(img, (230, 240), (220, 235), (0, 0, 0), 2, tipLength=0.2)
        cv2.putText(img, "a,b", (220, 210), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        
        # Save image
        cv2.imwrite("examples/sample_nfa.png", img)
        print("✓ Created example image: examples/sample_nfa.png")
        
        return "examples/sample_nfa.png"
    
    def run_interactive(self):
        """Run interactive mode"""
        print("\n" + "=" * 60)
        print("FINITE AUTOMATA CONVERTER")
        print("=" * 60)
        
        current_automaton = None
        
        while True:
            print("\nMAIN MENU:")
            print("1. Detect automaton from image")
            print("2. Convert NFA to DFA")
            print("3. Convert DFA to NFA")
            print("4. Visualize current automaton")
            print("5. Test current automaton")
            print("6. Create example image")
            print("7. Generate comprehensive report")
            print("8. Exit")
            
            choice = input("\nEnter choice (1-8): ").strip()
            
            if choice == '1':
                image_path = input("Enter image path: ").strip()
                if image_path == "":
                    image_path = "examples/sample_nfa.png"
                    if not os.path.exists(image_path):
                        print("Creating example image first...")
                        image_path = self.create_example_image()
                
                current_automaton = self.detect_from_image(image_path)
            
            elif choice == '2':
                if current_automaton is None:
                    print("No automaton loaded. Please detect one first.")
                else:
                    converted = self.convert_automaton(current_automaton, to_dfa=True)
                    self.visualize_automaton(current_automaton, "original")
                    self.visualize_automaton(converted, "converted_dfa")
                    self.visualizer.visualize_comparison(current_automaton, converted)
                    
                    # Test conversion
                    self.test_conversion(current_automaton, converted)
                    
                    # Generate report
                    test_strings = self.generate_test_strings(current_automaton.alphabet, max_length=3)
                    self.visualizer.generate_report(current_automaton, converted, test_strings)
            
            elif choice == '3':
                if current_automaton is None:
                    print("No automaton loaded. Please detect one first.")
                else:
                    if current_automaton.type != "DFA":
                        print("Current automaton is not a DFA. Please convert to DFA first or load a DFA.")
                    else:
                        converted = self.convert_automaton(current_automaton, to_dfa=False)
                        self.visualize_automaton(current_automaton, "original_dfa")
                        self.visualize_automaton(converted, "converted_nfa")
            
            elif choice == '4':
                if current_automaton is None:
                    print("No automaton loaded.")
                else:
                    self.visualize_automaton(current_automaton)
            
            elif choice == '5':
                if current_automaton is None:
                    print("No automaton loaded.")
                else:
                    test_strings = self.generate_test_strings(current_automaton.alphabet, max_length=3)
                    print(f"\nTesting {len(test_strings)} strings...")
                    for test_str in test_strings:
                        result = self.converter.simulate(current_automaton, test_str)
                        print(f"  '{test_str}': {'ACCEPTED' if result else 'REJECTED'}")
            
            elif choice == '6':
                self.create_example_image()
            
            elif choice == '7':
                if current_automaton is None:
                    print("No automaton loaded.")
                else:
                    # For report, we need both original and converted
                    if current_automaton.type == "NFA":
                        converted = self.converter.nfa_to_dfa(current_automaton)
                    else:
                        converted = self.converter.dfa_to_nfa(current_automaton)
                    
                    test_strings = self.generate_test_strings(current_automaton.alphabet, max_length=3)
                    self.visualizer.generate_report(current_automaton, converted, test_strings)
            
            elif choice == '8':
                print("Goodbye!")
                break
            
            else:
                print("Invalid choice. Please try again.")

def main():
    """Main function"""
    app = FAConverterApp()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == '--detect':
            image_path = sys.argv[2] if len(sys.argv) > 2 else "examples/sample_nfa.png"
            automaton = app.detect_from_image(image_path)
            
            if automaton:
                # Auto-convert NFA to DFA
                if automaton.type == "NFA":
                    converted = app.convert_automaton(automaton, to_dfa=True)
                    
                    # Generate outputs
                    app.visualize_automaton(automaton, "detected_nfa")
                    app.visualize_automaton(converted, "converted_dfa")
                    app.visualizer.visualize_comparison(automaton, converted)
                    
                    # Test and report
                    test_strings = app.generate_test_strings(automaton.alphabet, max_length=3)
                    app.test_conversion(automaton, converted)
                    app.visualizer.generate_report(automaton, converted, test_strings)
        
        elif sys.argv[1] == '--example':
            app.create_example_image()
            print("Example image created. Run with --detect to test.")
        
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Usage: python main.py [--detect <image_path>] [--example]")
            print("       python main.py (for interactive mode)")
    
    else:
        # Run interactive mode
        app.run_interactive()

if __name__ == "__main__":
    main()
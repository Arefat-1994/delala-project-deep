import cv2
import numpy as np
import math
from circle_detector import CircleDetector
from arrow_detector import ArrowDetector
from text_extractor import TextExtractor

class StateDetector:
    def __init__(self, tesseract_path=None):
        self.circle_detector = CircleDetector()
        self.arrow_detector = ArrowDetector()
        self.text_extractor = TextExtractor(tesseract_path)
    
    def detect_automaton(self, image_path):
        """Main function to detect automaton from image"""
        print(f"Processing image: {image_path}")
        
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Cannot load image: {image_path}")
        
        # Step 1: Detect circles (states)
        print("Step 1: Detecting circles...")
        circles = self.circle_detector.detect_circles(image)
        circles = self.circle_detector.detect_double_circles(image, circles)
        print(f"  Found {len(circles)} circles")
        
        # Step 2: Extract text
        print("Step 2: Extracting text...")
        text_regions = self.text_extractor.extract_text_regions(image)
        print(f"  Found {len(text_regions)} text regions")
        
        # Step 3: Match text to circles
        print("Step 3: Matching text to circles...")
        circle_map = self.circle_detector.find_circle_text_relation(circles, text_regions)
        
        # Step 4: Detect arrows
        print("Step 4: Detecting arrows...")
        arrows = self.arrow_detector.detect_arrows(image)
        print(f"  Found {len(arrows)} arrows")
        
        # Step 5: Extract arrow labels
        print("Step 5: Extracting arrow labels...")
        arrows = self.arrow_detector.extract_arrow_labels(arrows, text_regions)
        
        # Step 6: Detect start states (from start arrows)
        print("Step 6: Detecting start states...")
        start_arrows = self.arrow_detector.detect_start_arrows(arrows, circles)
        print(f"  Found {len(start_arrows)} start arrows")
        
        # Step 7: Detect transitions
        print("Step 7: Detecting transitions...")
        transitions = self.arrow_detector.detect_transition_arrows(arrows, circles)
        print(f"  Found {len(transitions)} transitions")
        
        # Step 8: Detect self-loops
        print("Step 8: Detecting self-loops...")
        self_loops = self.arrow_detector.detect_self_loops(arrows, circles)
        print(f"  Found {len(self_loops)} self-loops")
        
        # Step 9: Identify final states (double circles)
        print("Step 9: Identifying final states...")
        final_states = [circle for circle in circles if circle['type'] == 'double']
        print(f"  Found {len(final_states)} final states")
        
        # Step 10: Create state objects
        print("Step 10: Creating automaton model...")
        automaton_data = self.create_automaton_data(
            circles, start_arrows, transitions, self_loops, final_states
        )
        
        # Step 11: Visualize results
        print("Step 11: Visualizing results...")
        self.visualize_all(image, circles, arrows, start_arrows, 
                          transitions, self_loops, final_states, text_regions)
        
        return automaton_data
    
    def create_automaton_data(self, circles, start_arrows, transitions, self_loops, final_states):
        """Create automaton data structure from detected elements"""
        automaton_data = {
            'states': {},
            'start_states': [],
            'final_states': [],
            'transitions': [],
            'self_loops': []
        }
        
        # Create state entries
        for circle in circles:
            state_name = circle.get('name', 'unknown')
            automaton_data['states'][state_name] = {
                'position': circle['center'],
                'radius': circle['radius'],
                'is_final': circle['type'] == 'double'
            }
        
        # Mark start states
        for arrow in start_arrows:
            if 'target_circle' in arrow:
                target_name = arrow['target_circle'].get('name')
                if target_name:
                    automaton_data['start_states'].append(target_name)
                    if target_name in automaton_data['states']:
                        automaton_data['states'][target_name]['is_start'] = True
        
        # Mark final states
        for circle in final_states:
            state_name = circle.get('name')
            if state_name and state_name in automaton_data['states']:
                automaton_data['states'][state_name]['is_final'] = True
                automaton_data['final_states'].append(state_name)
        
        # Add transitions
        for arrow in transitions:
            if 'source_circle' in arrow and 'target_circle' in arrow:
                source_name = arrow['source_circle'].get('name')
                target_name = arrow['target_circle'].get('name')
                label = arrow.get('label', 'ε')
                
                if source_name and target_name:
                    automaton_data['transitions'].append({
                        'from': source_name,
                        'to': target_name,
                        'label': label
                    })
        
        # Add self-loops
        for arrow in self_loops:
            if 'circle' in arrow:
                state_name = arrow['circle'].get('name')
                label = arrow.get('label', 'ε')
                
                if state_name:
                    automaton_data['self_loops'].append({
                        'state': state_name,
                        'label': label
                    })
        
        return automaton_data
    
    def visualize_all(self, image, circles, arrows, start_arrows, 
                     transitions, self_loops, final_states, text_regions):
        """Create comprehensive visualization"""
        # Create visualization image
        vis_image = image.copy()
        
        # Draw circles with different colors
        for circle in circles:
            center = circle['center']
            radius = circle['radius']
            
            if circle['type'] == 'double':
                # Final state - red double circle
                cv2.circle(vis_image, center, radius, (0, 0, 255), 3)
                inner_radius = int(radius * 0.7)
                cv2.circle(vis_image, center, inner_radius, (0, 0, 255), 2)
            else:
                # Regular state - green circle
                cv2.circle(vis_image, center, radius, (0, 255, 0), 2)
            
            # Draw state name
            if 'name' in circle:
                cv2.putText(vis_image, circle['name'], 
                          (center[0] - 15, center[1] - radius - 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        
        # Draw start arrows (blue)
        for arrow in start_arrows:
            start = arrow['start']
            end = arrow['end']
            cv2.arrowedLine(vis_image, start, end, (255, 0, 0), 3, tipLength=0.3)
        
        # Draw transitions (yellow)
        for arrow in transitions:
            start = arrow['start']
            end = arrow['end']
            cv2.arrowedLine(vis_image, start, end, (0, 255, 255), 2, tipLength=0.2)
            
            # Draw label
            if 'label' in arrow and arrow['label']:
                mid_x = (start[0] + end[0]) // 2
                mid_y = (start[1] + end[1]) // 2
                cv2.putText(vis_image, arrow['label'], 
                          (mid_x + 10, mid_y - 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Draw self-loops (magenta)
        for arrow in self_loops:
            start = arrow['start']
            end = arrow['end']
            cv2.arrowedLine(vis_image, start, end, (255, 0, 255), 2, tipLength=0.2)
            
            # Draw label
            if 'label' in arrow and arrow['label']:
                mid_x = (start[0] + end[0]) // 2
                mid_y = (start[1] + end[1]) // 2
                cv2.putText(vis_image, arrow['label'], 
                          (mid_x + 10, mid_y - 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)
        
        # Draw legend
        self.draw_legend(vis_image)
        
        # Save visualization
        cv2.imwrite('outputs/detection_result.png', vis_image)
        
        # Display
        height, width = vis_image.shape[:2]
        scale = min(800/height, 1200/width)
        if scale < 1:
            new_width = int(width * scale)
            new_height = int(height * scale)
            vis_image = cv2.resize(vis_image, (new_width, new_height))
        
        cv2.imshow('Automaton Detection Result', vis_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        print(f"Visualization saved to: outputs/detection_result.png")
        
        return vis_image
    
    def draw_legend(self, image):
        """Draw legend on the image"""
        height, width = image.shape[:2]
        
        legend_start_x = width - 200
        legend_start_y = 50
        
        # Legend background
        cv2.rectangle(image, (legend_start_x - 10, legend_start_y - 20),
                     (width - 10, legend_start_y + 180), (240, 240, 240), -1)
        cv2.rectangle(image, (legend_start_x - 10, legend_start_y - 20),
                     (width - 10, legend_start_y + 180), (0, 0, 0), 2)
        
        # Legend title
        cv2.putText(image, "LEGEND", (legend_start_x, legend_start_y),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        # Start state (blue arrow)
        y_offset = 30
        cv2.arrowedLine(image, (legend_start_x, legend_start_y + y_offset),
                       (legend_start_x + 40, legend_start_y + y_offset),
                       (255, 0, 0), 2, tipLength=0.3)
        cv2.putText(image, "Start State", (legend_start_x + 50, legend_start_y + y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        # Final state (red double circle)
        y_offset += 30
        cv2.circle(image, (legend_start_x + 20, legend_start_y + y_offset), 15, (0, 0, 255), 2)
        cv2.circle(image, (legend_start_x + 20, legend_start_y + y_offset), 10, (0, 0, 255), 2)
        cv2.putText(image, "Final State", (legend_start_x + 50, legend_start_y + y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        # Regular state (green circle)
        y_offset += 30
        cv2.circle(image, (legend_start_x + 20, legend_start_y + y_offset), 15, (0, 255, 0), 2)
        cv2.putText(image, "Regular State", (legend_start_x + 50, legend_start_y + y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        # Transition (yellow arrow)
        y_offset += 30
        cv2.arrowedLine(image, (legend_start_x, legend_start_y + y_offset),
                       (legend_start_x + 40, legend_start_y + y_offset),
                       (0, 255, 255), 2, tipLength=0.2)
        cv2.putText(image, "Transition", (legend_start_x + 50, legend_start_y + y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        
        # Self-loop (magenta arrow)
        y_offset += 30
        cv2.arrowedLine(image, (legend_start_x, legend_start_y + y_offset),
                       (legend_start_x + 40, legend_start_y + y_offset),
                       (255, 0, 255), 2, tipLength=0.2)
        cv2.putText(image, "Self-loop", (legend_start_x + 50, legend_start_y + y_offset + 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
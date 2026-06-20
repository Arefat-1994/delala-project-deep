import cv2
import numpy as np
import math

class ArrowDetector:
    def __init__(self):
        self.min_arrow_length = 20
        self.arrow_head_angle = 30  # degrees
        
    def detect_arrows(self, image):
        """Detect arrows in the image"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Edge detection
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # Line detection using Hough Transform
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 
                               threshold=50, 
                               minLineLength=30, 
                               maxLineGap=10)
        
        arrows = []
        
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                length = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                
                if length > self.min_arrow_length:
                    # Detect arrow head
                    has_head = self.detect_arrow_head(image, x1, y1, x2, y2)
                    
                    # Determine direction
                    direction = (x2 - x1, y2 - y1)
                    
                    arrows.append({
                        'start': (x1, y1),
                        'end': (x2, y2),
                        'length': length,
                        'has_head': has_head,
                        'direction': direction,
                        'angle': math.atan2(direction[1], direction[0])
                    })
        
        return arrows
    
    def detect_arrow_head(self, image, x1, y1, x2, y2):
        """Detect if line has an arrow head"""
        # Create ROI around the line end
        roi_size = 30
        roi_x1 = max(0, x2 - roi_size)
        roi_y1 = max(0, y2 - roi_size)
        roi_x2 = min(image.shape[1], x2 + roi_size)
        roi_y2 = min(image.shape[0], y2 + roi_size)
        
        roi = image[roi_y1:roi_y2, roi_x1:roi_x2]
        
        if roi.size == 0:
            return False
        
        # Convert to grayscale and threshold
        gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray_roi, 127, 255, cv2.THRESH_BINARY_INV)
        
        # Find contours in ROI
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Check for triangle-shaped contours (arrow heads)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 10:  # Minimum size
                hull = cv2.convexHull(contour)
                approx = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True)
                
                # Triangle detection (arrow head)
                if len(approx) == 3:
                    return True
        
        return False
    
    def detect_start_arrows(self, arrows, circles):
        """Detect which arrows are start arrows (pointing from outside)"""
        start_arrows = []
        
        for arrow in arrows:
            if arrow['has_head']:
                # Check if arrow starts outside any circle and ends inside a circle
                arrow_start = arrow['start']
                arrow_end = arrow['end']
                
                # Find if arrow end is inside any circle
                target_circle = None
                for circle in circles:
                    center = circle['center']
                    radius = circle['radius']
                    
                    distance_to_center = math.sqrt(
                        (arrow_end[0] - center[0])**2 + 
                        (arrow_end[1] - center[1])**2
                    )
                    
                    if distance_to_center < radius:
                        target_circle = circle
                        break
                
                # Check if arrow start is outside all circles
                if target_circle:
                    start_in_circle = False
                    for circle in circles:
                        center = circle['center']
                        radius = circle['radius']
                        
                        distance_to_center = math.sqrt(
                            (arrow_start[0] - center[0])**2 + 
                            (arrow_start[1] - center[1])**2
                        )
                        
                        if distance_to_center < radius:
                            start_in_circle = True
                            break
                    
                    if not start_in_circle:
                        arrow['target_circle'] = target_circle
                        arrow['type'] = 'start_arrow'
                        start_arrows.append(arrow)
        
        return start_arrows
    
    def detect_transition_arrows(self, arrows, circles):
        """Detect transition arrows between circles"""
        transitions = []
        
        for arrow in arrows:
            if arrow['has_head']:
                start_point = arrow['start']
                end_point = arrow['end']
                
                # Find source and target circles
                source_circle = None
                target_circle = None
                
                for circle in circles:
                    center = circle['center']
                    radius = circle['radius']
                    
                    # Check if start is in this circle
                    start_dist = math.sqrt((start_point[0] - center[0])**2 + 
                                         (start_point[1] - center[1])**2)
                    if start_dist < radius:
                        source_circle = circle
                    
                    # Check if end is in this circle
                    end_dist = math.sqrt((end_point[0] - center[0])**2 + 
                                       (end_point[1] - center[1])**2)
                    if end_dist < radius:
                        target_circle = circle
                
                if source_circle and target_circle:
                    arrow['source_circle'] = source_circle
                    arrow['target_circle'] = target_circle
                    arrow['type'] = 'transition'
                    transitions.append(arrow)
        
        return transitions
    
    def detect_self_loops(self, arrows, circles):
        """Detect self-loop arrows"""
        self_loops = []
        
        for arrow in arrows:
            start_point = arrow['start']
            end_point = arrow['end']
            
            # Check if start and end are in the same circle
            for circle in circles:
                center = circle['center']
                radius = circle['radius']
                
                start_dist = math.sqrt((start_point[0] - center[0])**2 + 
                                     (start_point[1] - center[1])**2)
                end_dist = math.sqrt((end_point[0] - center[0])**2 + 
                                   (end_point[1] - center[1])**2)
                
                if start_dist < radius and end_dist < radius:
                    # It's a self-loop
                    arrow['circle'] = circle
                    arrow['type'] = 'self_loop'
                    self_loops.append(arrow)
                    break
        
        return self_loops
    
    def extract_arrow_labels(self, arrows, text_regions):
        """Extract labels near arrows"""
        for arrow in arrows:
            # Find midpoint of arrow
            start = arrow['start']
            end = arrow['end']
            mid_x = (start[0] + end[0]) // 2
            mid_y = (start[1] + end[1]) // 2
            
            # Find nearest text
            nearest_text = None
            min_distance = float('inf')
            
            for text in text_regions:
                text_center = text['center']
                distance = math.sqrt((mid_x - text_center[0])**2 + 
                                   (mid_y - text_center[1])**2)
                
                # Text should be near the arrow but not too close to circles
                if distance < 50 and distance < min_distance:
                    min_distance = distance
                    nearest_text = text['text']
            
            arrow['label'] = nearest_text if nearest_text else ''
        
        return arrows
    
    def visualize_arrows(self, image, arrows, circles=None, title="Detected Arrows"):
        """Visualize detected arrows"""
        vis_image = image.copy()
        
        # Draw circles first if provided
        if circles:
            for circle in circles:
                center = circle['center']
                radius = circle['radius']
                if circle['type'] == 'double':
                    cv2.circle(vis_image, center, radius, (0, 0, 255), 2)
                else:
                    cv2.circle(vis_image, center, radius, (0, 255, 0), 2)
        
        # Draw arrows
        for arrow in arrows:
            start = arrow['start']
            end = arrow['end']
            
            # Color by type
            if arrow.get('type') == 'start_arrow':
                color = (255, 0, 0)  # Blue for start arrows
                thickness = 3
            elif arrow.get('type') == 'transition':
                color = (0, 255, 255)  # Yellow for transitions
                thickness = 2
            elif arrow.get('type') == 'self_loop':
                color = (255, 0, 255)  # Magenta for self-loops
                thickness = 2
            else:
                color = (128, 128, 128)  # Gray for unknown
                thickness = 1
            
            # Draw line
            cv2.line(vis_image, start, end, color, thickness)
            
            # Draw arrow head
            if arrow['has_head']:
                self.draw_arrow_head(vis_image, start, end, color, thickness)
            
            # Draw label
            if 'label' in arrow and arrow['label']:
                mid_x = (start[0] + end[0]) // 2
                mid_y = (start[1] + end[1]) // 2
                cv2.putText(vis_image, arrow['label'], 
                          (mid_x + 5, mid_y - 5),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Display
        height, width = vis_image.shape[:2]
        scale = min(800/height, 1200/width)
        if scale < 1:
            new_width = int(width * scale)
            new_height = int(height * scale)
            vis_image = cv2.resize(vis_image, (new_width, new_height))
        
        cv2.imshow(title, vis_image)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        return vis_image
    
    def draw_arrow_head(self, image, start, end, color, thickness):
        """Draw an arrow head at the end of a line"""
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        
        # Arrow head length
        head_length = 15
        
        # Calculate points for arrow head
        angle1 = angle + math.radians(30)
        angle2 = angle - math.radians(30)
        
        point1 = (
            int(end[0] - head_length * math.cos(angle1)),
            int(end[1] - head_length * math.sin(angle1))
        )
        
        point2 = (
            int(end[0] - head_length * math.cos(angle2)),
            int(end[1] - head_length * math.sin(angle2))
        )
        
        # Draw arrow head
        cv2.line(image, end, point1, color, thickness)
        cv2.line(image, end, point2, color, thickness)
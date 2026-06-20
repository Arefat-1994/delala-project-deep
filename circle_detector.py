import cv2
import numpy as np
import math

class CircleDetector:
    def __init__(self):
        self.min_radius = 15
        self.max_radius = 100
        
    def detect_circles(self, image):
        """Detect circles in the image using Hough Circle Transform"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (9, 9), 2)
        
        # Use Hough Circle Transform
        circles = cv2.HoughCircles(
            blurred,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=30,
            param1=50,
            param2=30,
            minRadius=self.min_radius,
            maxRadius=self.max_radius
        )
        
        detected_circles = []
        
        if circles is not None:
            circles = np.uint16(np.around(circles))
            
            for circle in circles[0, :]:
                x, y, r = circle
                detected_circles.append({
                    'center': (x, y),
                    'radius': r,
                    'bbox': (x - r, y - r, x + r, y + r),
                    'type': 'single'  # Will be updated later
                })
        
        return detected_circles
    
    def detect_double_circles(self, image, circles):
        """Detect which circles are double circles (final states)"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        binary = cv2.adaptiveThreshold(gray, 255, 
                                      cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                      cv2.THRESH_BINARY_INV, 11, 2)
        
        double_circles = []
        
        for circle in circles:
            x, y, r = circle['center'][0], circle['center'][1], circle['radius']
            
            # Create mask for the circle
            mask = np.zeros_like(binary)
            cv2.circle(mask, (x, y), r, 255, -1)
            
            # Apply mask to binary image
            masked = cv2.bitwise_and(binary, mask)
            
            # Count non-zero pixels at different radii
            inner_radius = int(r * 0.7)
            outer_radius = r
            
            # Create annular ring mask (between inner and outer radius)
            annular_mask = np.zeros_like(binary)
            cv2.circle(annular_mask, (x, y), outer_radius, 255, -1)
            cv2.circle(annular_mask, (x, y), inner_radius, 0, -1)
            
            annular_pixels = cv2.countNonZero(cv2.bitwise_and(masked, annular_mask))
            
            # Create inner circle mask
            inner_mask = np.zeros_like(binary)
            cv2.circle(inner_mask, (x, y), inner_radius, 255, -1)
            inner_pixels = cv2.countNonZero(cv2.bitwise_and(masked, inner_mask))
            
            # Determine if it's a double circle
            # Double circles should have significant white pixels in both inner and annular regions
            inner_ratio = inner_pixels / (math.pi * inner_radius * inner_radius)
            annular_ratio = annular_pixels / (math.pi * (outer_radius**2 - inner_radius**2))
            
            if inner_ratio > 0.3 and annular_ratio > 0.3:
                circle['type'] = 'double'
                circle['inner_radius'] = inner_radius
                double_circles.append(circle)
            else:
                circle['type'] = 'single'
        
        return circles
    
    def detect_ellipses(self, image):
        """Detect ellipses (sometimes states are drawn as ellipses)"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        ellipses = []
        
        for contour in contours:
            if len(contour) >= 5:  # Need at least 5 points for ellipse fitting
                try:
                    ellipse = cv2.fitEllipse(contour)
                    (x, y), (MA, ma), angle = ellipse
                    
                    # Check if it's roughly circular (not too elongated)
                    if 0.7 < MA/ma < 1.3 and MA > self.min_radius * 2 and MA < self.max_radius * 2:
                        radius = int((MA + ma) / 4)
                        ellipses.append({
                            'center': (int(x), int(y)),
                            'radius': radius,
                            'bbox': (int(x - radius), int(y - radius), 
                                    int(x + radius), int(y + radius)),
                            'type': 'ellipse',
                            'angle': angle
                        })
                except:
                    continue
        
        return ellipses
    
    def find_circle_text_relation(self, circles, text_regions):
        """Find which text belongs to which circle"""
        circle_text_map = {}
        
        for i, circle in enumerate(circles):
            circle_center = circle['center']
            circle_radius = circle['radius']
            best_text = None
            best_distance = float('inf')
            
            for text in text_regions:
                text_center = text['center']
                
                # Calculate distance between centers
                distance = math.sqrt((circle_center[0] - text_center[0])**2 + 
                                   (circle_center[1] - text_center[1])**2)
                
                # Text should be inside or very close to circle
                if distance < circle_radius * 1.5:
                    if distance < best_distance:
                        best_distance = distance
                        best_text = text['text']
            
            # Assign name
            if best_text:
                circle['name'] = best_text
            else:
                circle['name'] = f"q{i}"
            
            circle_text_map[circle['name']] = circle
        
        return circle_text_map
    
    def visualize_circles(self, image, circles, title="Detected Circles"):
        """Visualize detected circles"""
        vis_image = image.copy()
        
        # Draw circles
        for circle in circles:
            center = circle['center']
            radius = circle['radius']
            
            # Draw outer circle
            if circle['type'] == 'double':
                color = (0, 0, 255)  # Red for final states
                # Draw inner circle too
                inner_radius = int(radius * 0.7)
                cv2.circle(vis_image, center, inner_radius, color, 2)
            else:
                color = (0, 255, 0)  # Green for regular states
            
            cv2.circle(vis_image, center, radius, color, 2)
            
            # Draw center point
            cv2.circle(vis_image, center, 3, (255, 0, 0), -1)
            
            # Label with name
            if 'name' in circle:
                cv2.putText(vis_image, circle['name'], 
                          (center[0] - 10, center[1] - radius - 10),
                          cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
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
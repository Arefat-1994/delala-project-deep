import cv2
import pytesseract
import numpy as np
import re

class TextExtractor:
    def __init__(self, tesseract_path=None):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def extract_text_regions(self, image):
        """Extract text regions from image using OCR"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding for better OCR
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Use pytesseract to get data
        custom_config = r'--oem 3 --psm 6'
        data = pytesseract.image_to_data(binary, config=custom_config, 
                                        output_type=pytesseract.Output.DICT)
        
        text_regions = []
        
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            if int(data['conf'][i]) > 60:  # Confidence threshold
                text = data['text'][i].strip()
                if text and len(text) > 0:
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    
                    # Clean text (remove non-alphanumeric except common symbols)
                    cleaned_text = self.clean_text(text)
                    
                    if cleaned_text:
                        text_regions.append({
                            'text': cleaned_text,
                            'bbox': (x, y, w, h),
                            'center': (x + w//2, y + h//2),
                            'confidence': data['conf'][i]
                        })
        
        # Merge nearby text regions
        text_regions = self.merge_nearby_text(text_regions)
        
        return text_regions
    
    def clean_text(self, text):
        """Clean and normalize extracted text"""
        # Remove unwanted characters but keep common automata symbols
        text = text.strip()
        
        # Common state names: q0, q1, s0, s1, etc.
        if re.match(r'^[qs]\d+$', text, re.IGNORECASE):
            return text.lower()
        
        # Common symbols: a, b, 0, 1, ε, epsilon
        if len(text) == 1 and text in 'ab01ε':
            return text
        
        # Multi-character symbols
        if text.lower() in ['epsilon', 'ε']:
            return 'ε'
        
        # Remove if it looks like noise
        if len(text) > 10:  # Probably not a label
            return ''
        
        return text
    
    def merge_nearby_text(self, text_regions, threshold=20):
        """Merge text regions that are very close to each other"""
        if not text_regions:
            return []
        
        merged = []
        used = [False] * len(text_regions)
        
        for i, region in enumerate(text_regions):
            if not used[i]:
                # Start new merged region
                current = region.copy()
                used[i] = True
                
                # Look for nearby regions
                for j in range(i + 1, len(text_regions)):
                    if not used[j]:
                        other = text_regions[j]
                        
                        # Calculate distance between centers
                        dist = np.sqrt((current['center'][0] - other['center'][0])**2 +
                                      (current['center'][1] - other['center'][1])**2)
                        
                        if dist < threshold:
                            # Merge regions
                            x1, y1, w1, h1 = current['bbox']
                            x2, y2, w2, h2 = other['bbox']
                            
                            new_x = min(x1, x2)
                            new_y = min(y1, y2)
                            new_w = max(x1 + w1, x2 + w2) - new_x
                            new_h = max(y1 + h1, y2 + h2) - new_y
                            
                            current['bbox'] = (new_x, new_y, new_w, new_h)
                            current['center'] = (new_x + new_w//2, new_y + new_h//2)
                            current['text'] = current['text'] + other['text']
                            used[j] = True
                
                merged.append(current)
        
        return merged
    
    def extract_text_near_points(self, image, points, radius=30):
        """Extract text near specific points"""
        text_regions = self.extract_text_regions(image)
        
        point_text_map = {}
        
        for point in points:
            nearest_text = None
            min_distance = float('inf')
            
            for region in text_regions:
                region_center = region['center']
                distance = np.sqrt((point[0] - region_center[0])**2 +
                                 (point[1] - region_center[1])**2)
                
                if distance < radius and distance < min_distance:
                    min_distance = distance
                    nearest_text = region['text']
            
            point_text_map[tuple(point)] = nearest_text
        
        return point_text_map
    
    def visualize_text_regions(self, image, text_regions, title="Detected Text"):
        """Visualize detected text regions"""
        vis_image = image.copy()
        
        for region in text_regions:
            x, y, w, h = region['bbox']
            
            # Draw bounding box
            cv2.rectangle(vis_image, (x, y), (x + w, y + h), (0, 255, 255), 2)
            
            # Draw text
            cv2.putText(vis_image, region['text'], (x, y - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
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
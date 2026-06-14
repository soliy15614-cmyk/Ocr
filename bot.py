#!/usr/bin/env python3

import os
import glob
import cv2
import numpy as np
import pytesseract

# ======================= PREMIUM COLORS =======================
C1 = "\033[38;5;51m"      # Cyan
C2 = "\033[38;5;199m"     # Pink
C3 = "\033[38;5;226m"     # Yellow
C4 = "\033[38;5;46m"      # Green
C5 = "\033[38;5;196m"     # Red
WHITE = "\033[97m"
BOLD = "\033[1m"
RESET = "\033[0m"

LINE = f"{C1}{'─'*60}{RESET}"

# NOTE FOR WINDOWS USERS: 
# If you haven't added Tesseract to your system path, uncomment the line below 
# and update the path to your actual tesseract.exe location:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ============================================================
# OCR FUNCTION (Extracted from your original script)
# ============================================================
def solve_captcha_from_file(image_path):
    try:
        # Read the image file from the disk
        img = cv2.imread(image_path, cv2.IMREAD_COLOR)
        
        if img is None:
            return None
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        kernel = np.ones((2, 2), np.uint8)
        processed = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        boxes = []
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            if w > 4 and h > 10:
                boxes.append((x, y, w, h))
        
        boxes = sorted(boxes, key=lambda b: b[0])
        
        config = r'--oem 3 --psm 10 -c tessedit_char_whitelist=0123456789'
        
        result = ""
        for i, (x, y, w, h) in enumerate(boxes):
            if i == 0:
                continue
            roi = processed[y:y+h, x:x+w]
            roi = cv2.copyMakeBorder(roi, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=0)
            roi = cv2.bitwise_not(roi)
            roi = cv2.resize(roi, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
            _, roi = cv2.threshold(roi, 150, 255, cv2.THRESH_BINARY)
            
            text = pytesseract.image_to_string(roi, config=config).strip()
            
            if text.isdigit():
                result += text
                if len(result) == 4:
                    break
        
        return result if len(result) == 4 else None
        
    except Exception as e:
        return None

# ============================================================
# MAIN FUNCTION
# ============================================================
def main():
    print(LINE)
    print(f"{C2}{BOLD}   📁 LOCAL CAPTCHA SOLVER (PNG / JPG) 📁{RESET}")
    print(LINE)
    
    # Search for image extensions in the current execution directory
    extensions = ('*.png', '*.jpg', '*.jpeg')
    image_files = []
    for ext in extensions:
        image_files.extend(glob.glob(ext))
    
    if not image_files:
        print(f"{C5}❌ No image files (.png, .jpg, .jpeg) found in this folder!{RESET}")
        print(LINE)
        return

    print(f"{C3}🔎 Total Images Found: {len(image_files)}{RESET}\n")
    
    for filename in image_files:
        print(f"{C1}Processing File: {WHITE}{filename}{RESET}")
        
        # Process and solve the captcha file
        digits = solve_captcha_from_file(filename)
        
        if digits:
            print(f"  {C4}➨ 🔓 CAPTCHA CODE: {BOLD}{digits}{RESET}")
        else:
            print(f"  {C5}➨ ❌ Could not recognize text reliably!{RESET}")
        print(f"{C1}{'-'*40}{RESET}")
        
    print(f"\n{C4}✅ Execution finished for all images!{RESET}")
    print(LINE)

if __name__ == "__main__":
    main()

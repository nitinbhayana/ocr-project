import runpod
import easyocr
import cv2
import numpy as np
import requests

# Initialize Reader outside the handler for performance
print("Loading EasyOCR models...")
reader = easyocr.Reader(['en'], gpu=False)

def handler(job):
    job_input = job.get("input", {})
    image_url = job_input.get("image_url")

    if not image_url:
        return {"error": "Missing 'image_url' in input payload."}

    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to download image: {str(e)}"}

    image_array = np.asarray(bytearray(response.content), dtype=np.uint8)
    img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
    
    if img is None:
        return {"error": "Failed to decode image."}

    try:
        height, width = img.shape[:2]
        results = reader.readtext(img, paragraph=True)
        
        text_list = []
        mask = np.zeros((height, width), dtype=np.uint8)
        
        for (bbox, text) in results:
            points = np.array(bbox, dtype=int)
            x_min, y_min = np.min(points, axis=0)
            x_max, y_max = np.max(points, axis=0)
            text_list.append(text)
            mask[y_min:y_max, x_min:x_max] = 1
                
        percentage = (np.sum(mask) / (height * width)) * 100
        return {"text": text_list, "area_percentage": round(float(percentage), 2), "status": "success"}

    except Exception as e:
        return {"error": f"Processing error: {str(e)}"}

runpod.serverless.start({"handler": handler})

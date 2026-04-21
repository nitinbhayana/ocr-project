FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install runpod easyocr opencv-python-headless requests

COPY handler.py .

CMD ["python", "handler.py"]

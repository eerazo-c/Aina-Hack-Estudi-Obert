ARG PYTHON_VERSION=3.11-slim
FROM python:${PYTHON_VERSION}

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git libegl1 libglib2.0-0 libgl1 libgomp1 libsm6 libxext6 libxrender1 ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --retries 5 --timeout 120 -r requirements.txt

RUN mkdir -p /app/data/uploads && chmod -R 777 /app/data

COPY ./app /app/app
RUN python -c "import cv2, mediapipe as mp; detector = mp.solutions.hands.Hands(static_image_mode=True, max_num_hands=2); detector.close(); print('MediaPipe', mp.__version__, '| OpenCV', cv2.__version__, '| EGL disponible')"
EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

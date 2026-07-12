# A minimal image to run the API. Using "slim" keeps the image small
# instead of the full python:3.11 image, which includes a lot of
# build tools we don't need at runtime.
FROM python:3.11-slim

WORKDIR /app

# Copy just the requirements file first (not the whole project) so
# Docker can cache this layer - it only re-runs pip install when
# requirements.txt actually changes, not on every code edit.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the rest of the project
COPY . .

EXPOSE 8000

# --host 0.0.0.0 is required so the server accepts connections from
# outside the container, not just from localhost inside it.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

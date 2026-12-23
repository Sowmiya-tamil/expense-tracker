# Use a lightweight official Python image
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy and install Python dependencies first (better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project files into the container
COPY . .

# Make sure the folder for the SQLite database exists
RUN mkdir -p /app/instance

# Declare the volume location for persistent SQLite storage
VOLUME ["/app/instance"]

# Expose Flask's port
EXPOSE 5000

# Run the Flask application
CMD ["python", "app.py"]

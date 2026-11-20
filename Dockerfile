# AI assistance (Google Gemini): helped structure the Dockerfile with Python 3.11-slim and system dependencies
# (git, libpq-dev) for container development; I configured the environment for my project.

# This is a Dockerfile for a Python application using the slim version of Python 3.11.
FROM python:3.11-slim

# Set the working directory inside the container to /app
WORKDIR /app

# Install system-level dependencies (Git, compilers, and database headers)
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*
    
# Copy the requirements.txt file into the container at /app
COPY requirements.txt .

# Install the dependencies specified in requirements.txt without using the cache to reduce image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy the current directory contents into the container at /app
COPY . .

# Expose port 5000 to allow communication to/from the container
CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
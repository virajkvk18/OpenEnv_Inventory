FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# Copy configuration and lock files
COPY pyproject.toml uv.lock ./

# Install the project and dependencies
RUN pip install --no-cache-dir .

# Copy the rest of the code
COPY . .

# OpenEnv identification
LABEL "openenv"="true"

EXPOSE 7860

# Launch using the entry point we just validated!
CMD ["server"]
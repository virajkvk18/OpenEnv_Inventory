FROM python:3.10-slim

WORKDIR /app

# 1. Install system dependencies
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

# 2. Copy EVERYTHING first (This includes README.md, environment/, and server/)
COPY . .

# 3. Now install the project
# Since all folders and the README are now in /app, this will work
RUN pip install --no-cache-dir .

# 4. OpenEnv identification
LABEL "openenv"="true"

EXPOSE 7860

# 5. Launch using the 'server' entry point
CMD ["server"]

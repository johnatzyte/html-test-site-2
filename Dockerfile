# Use a slim Python base image
FROM python:3.12-slim

# Set working dir
WORKDIR /app

# Install system dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates


# Download the latest installer
ADD https://astral.sh/uv/install.sh /uv-installer.sh

# Run the installer then remove it
RUN sh /uv-installer.sh && rm /uv-installer.sh

# Ensure the installed binary is on the `PATH`
ENV PATH="/root/.local/bin/:$PATH"

# Copy project files
COPY pyproject.toml uv.lock /app/
COPY . /app


# Install Python dependencies
RUN uv sync --locked

# Expose port
EXPOSE 8001

# Run with gunicorn + uvicorn worker
CMD ["uv", "run","gunicorn", "-w", "1", "main:app", "-b", "0.0.0.0:8001"]

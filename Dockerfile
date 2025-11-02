FROM python:3.11-slim

ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID
ARG GIT_USERNAME
ARG GIT_EMAIL

# Create the vscode user/group
RUN addgroup --gid $USER_GID $USERNAME \
 && adduser --disabled-password --gecos "" --uid $USER_UID --gid $USER_GID $USERNAME

# Install only what's needed
RUN apt-get update \
 && apt-get install -y --no-install-recommends git tree procps \
 && rm -rf /var/lib/apt/lists/* \
 && runuser -u $USERNAME -- git config --global user.name "$GIT_USERNAME" \
 && runuser -u $USERNAME -- git config --global user.email "$GIT_EMAIL"


WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

USER $USERNAME
CMD ["python", "-m", "debugpy", "--listen", "0.0.0.0:5678", "--wait-for-client", "-m", "fastapi", "dev", "app/main.py"]


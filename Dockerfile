FROM python:3.10-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Installation des dépendances système pour OpenCV
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# On copie les fichiers de configuration d'abord pour optimiser le cache
COPY pyproject.toml uv.lock ./

# Installer les dépendances sans installer le projet lui-même
RUN uv sync --frozen --no-install-project

# Copier le reste du code
COPY . .

# Lancer le script via uv
CMD ["uv", "run", "main.py"]


RUN curl -LO https://quarto.org/download/latest/quarto-linux-amd64.deb && \
    dpkg -i quarto-linux-amd64.deb && \
    rm quarto-linux-amd64.deb

  

RUN apt-get update && apt-get install -y \
    libgdal-dev \
    g++ \
    && rm -rf /var/lib/apt/lists/*


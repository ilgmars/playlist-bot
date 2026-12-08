# syntax=docker.io/docker/dockerfile:1.4

FROM python:3.12-slim-bookworm AS base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --upgrade pip
WORKDIR /app
EXPOSE 8000

FROM base AS deps
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir hatchling hatch-vcs 2>/dev/null; \
    pip install --no-cache-dir . "urllib3>=2.8.0"

FROM deps AS test
RUN pip install --no-cache-dir ".[dev]" "bandit[toml]"
COPY tests ./tests
COPY install.sh ./
COPY deploy ./deploy

FROM base AS runtime
COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin
RUN rm -rf /usr/local/lib/python3.12/ensurepip \
           /usr/local/lib/python3.12/site-packages/pip* \
           /usr/local/lib/python3.12/site-packages/setuptools* \
           /usr/local/bin/pip* \
           /usr/local/bin/setuptools*
COPY src/playlistbot ./src/playlistbot
ENTRYPOINT ["python", "-m", "playlistbot"]

# The full (non-slim) image ships Tk, which turtle needs.
FROM python:3.14-trixie

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/

RUN apt-get update \
    && apt-get install -y --no-install-recommends mpg123 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1

COPY pyproject.toml uv.lock .python-version README.md ./
COPY src ./src
RUN uv sync --locked --no-dev

CMD ["uv", "run", "--no-dev", "pongclone"]

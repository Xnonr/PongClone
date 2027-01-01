# The slim image has Python's _tkinter but not the Tk libraries, so add libtk8.6
# (it brings in libtcl8.6 and the X11 client libraries).
FROM python:3.14-slim-trixie

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/

RUN apt-get update \
    && apt-get install -y --no-install-recommends libtk8.6 mpg123 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1

COPY pyproject.toml uv.lock .python-version README.md ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

ENV PATH="/app/.venv/bin:$PATH"
CMD ["pongclone"]

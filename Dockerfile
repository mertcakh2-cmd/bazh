FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /opt/bazh
COPY pyproject.toml README.md ./
COPY bazhlang ./bazhlang
RUN pip install --no-cache-dir .

ENTRYPOINT ["bazh"]

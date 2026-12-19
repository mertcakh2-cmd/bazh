FROM python:3.12-slim
WORKDIR /plugin
COPY bazh-plugin.toml .
COPY src/ ./src/
RUN python -c "import pathlib,tomllib; d=tomllib.loads(pathlib.Path(\"bazh-plugin.toml\").read_text()); assert d.get(\"name\"); assert pathlib.Path(\"src/main.bzh\").is_file()"
CMD ["python", "-c", "print(\"Bazh example-hello plugin validated\")"]

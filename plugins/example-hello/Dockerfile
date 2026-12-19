FROM python:3.12-slim
WORKDIR /plugin
COPY bazh-plugin.toml .
COPY src/ ./src/
RUN python -c "import pathlib,tomllib; d=tomllib.loads(pathlib.Path('bazh-plugin.toml').read_text()); p=d['plugin']; assert p['name']=='example-hello'; assert pathlib.Path(p['entry']).is_file()"
LABEL org.opencontainers.image.title="Bazh Example Hello"
CMD ["python", "-c", "print('Bazh example-hello package validated')"]

FROM python:3.12-slim
WORKDIR /plugin
COPY bazh-plugin.toml .
COPY src/ ./src/
RUN python -c "import pathlib,tomllib; d=tomllib.loads(pathlib.Path('bazh-plugin.toml').read_text()); p=d['plugin']; assert p['name']=='time-tools'; assert pathlib.Path(p['entry']).is_file()"
LABEL org.opencontainers.image.title="Bazh Time Tools"
CMD ["python", "-c", "print('Bazh time-tools package validated')"]

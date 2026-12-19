FROM python:3.12-slim

WORKDIR /plugin

COPY bazh-plugin.toml /plugin/bazh-plugin.toml
COPY src/ /plugin/src/

RUN python -c "import pathlib,tomllib; d=tomllib.loads(pathlib.Path('/plugin/bazh-plugin.toml').read_text()); p=d['plugin']; assert p['name']=='example-hello'; assert pathlib.Path('/plugin',p['entry']).is_file(); print('Plugin validated')"

LABEL org.opencontainers.image.title="Bazh Example Hello"
LABEL org.opencontainers.image.source="https://github.com/mertcakh2-cmd/bazh"

CMD ["python", "-c", "print('Bazh plugin package ready')"]

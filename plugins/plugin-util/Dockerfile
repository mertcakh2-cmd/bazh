FROM python:3.12-slim

WORKDIR /plugin

COPY bazh-plugin.toml .
COPY src ./src

# Validate package metadata without executing plugin source.
RUN python -c "import pathlib,tomllib; p=pathlib.Path('bazh-plugin.toml'); d=tomllib.loads(p.read_text()); m=d['plugin']; assert m['name']=='plugin-util'; assert pathlib.Path(m['entry']).is_file(); print('Bazh plugin package validated')"

LABEL org.opencontainers.image.title="Bazh Plugin Util"
LABEL org.opencontainers.image.description="Source-only Bazh utility plugin"

CMD ["python", "-c", "print('Plugin package is ready. Run it with a compatible Bazh interpreter.')"]

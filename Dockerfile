FROM python:3.12-alpine

RUN addgroup -S portal && adduser -S -G portal portal
WORKDIR /app

COPY server.py check_access.py docker_entrypoint.py ./
COPY web ./web
RUN mkdir -p /app/runtime && chown -R portal:portal /app

USER portal
EXPOSE 8775

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import json, urllib.request; request=urllib.request.Request('http://127.0.0.1:8775/api/health', headers={'Host': '127.0.0.1:8776'}); data=json.load(urllib.request.urlopen(request, timeout=2)); assert data['ok']"

CMD ["python", "-u", "docker_entrypoint.py"]

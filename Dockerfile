FROM python:3.12-slim

LABEL io.modelcontextprotocol.server.name="io.github.Mattooo-9/ai-model-price-radar-mcp"

WORKDIR /app
RUN useradd -m -u 1000 mcpuser
COPY model_radar.py mcp_server.py ./
RUN chown -R mcpuser:mcpuser /app
USER mcpuser

ENTRYPOINT ["python", "mcp_server.py"]

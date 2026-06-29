FROM python:3.12-slim AS builder

WORKDIR /app

COPY backend/requirements/base.txt .
RUN pip install --user --no-cache-dirs -r base.txt

COPY backend/ .

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /root/.local /root/.local
COPY --from=builder /app .

ENV PATH=/root/.local/bin:$PATH

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

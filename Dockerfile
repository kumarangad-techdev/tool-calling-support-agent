FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml /app/
COPY app /app/app
COPY ui /app/ui
COPY data /app/data
RUN pip install --no-cache-dir ".[dev]" uvicorn streamlit
EXPOSE 8000 8501
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

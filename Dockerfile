FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# The GitHub Actions workflow passes in the commit ID, shown in the page footer.
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION
EXPOSE 5000
CMD ["python", "app.py"]

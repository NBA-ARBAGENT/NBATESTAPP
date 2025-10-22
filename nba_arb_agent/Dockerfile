
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=8080
ENV POLL_INTERVAL=60
ENV THR_DEFAULT=6
ENV BANKROLL=1000
ENV UNIT_SIZE=25
ENV STAKING_MODE=fixed
EXPOSE 8080
CMD ["python","app.py"]

FROM python:3.11-slim

ARG CONSUMER_USER=consumer
ARG CONSUMER_HOME=/home/${CONSUMER_USER}
RUN useradd --create-home --shell /bin/bash $CONSUMER_USER

WORKDIR ${CONSUMER_HOME}

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=${CONSUMER_USER}:${CONSUMER_USER} main.py .
USER $CONSUMER_USER

ENTRYPOINT ["python", "-u", "main.py"]
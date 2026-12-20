# Pub/Sub Consumer

Python service that asynchronously pulls messages from a Google Cloud Pub/Sub
subscription using `google-cloud-pubsub`. It logs each message ID and
acknowledges the message. Add application processing to `callback` before
acknowledging messages.

## Configuration

Set `SUBSCRIPTION_ID` and either `PROJECT_ID` or `GOOGLE_CLOUD_PROJECT`. The
runtime identity must have `roles/pubsub.subscriber` on the subscription or
project. Authentication uses Application Default Credentials (ADC).

## Run locally

```bash
gcloud auth application-default login
export PROJECT_ID=<>
export SUBSCRIPTION_ID=<>
python -m pip install -r requirements.txt
python main.py
```

## Run with Docker

```bash
docker build -t pubsub-consumer .
docker run --rm \
  -e PROJECT_ID=<> \
  -e SUBSCRIPTION_ID=<> \
  -v "$HOME/.config/gcloud:/home/consumer/.config/gcloud:ro" \
  pubsub-consumer
```

In Google Cloud, prefer the workload's attached identity over mounting local
credentials. The consumer handles SIGTERM for graceful shutdown.

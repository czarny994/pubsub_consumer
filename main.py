import logging
import os
import signal
from concurrent.futures import CancelledError
from types import FrameType

from google.cloud import pubsub_v1
from google.cloud.pubsub_v1.subscriber.futures import StreamingPullFuture
from google.cloud.pubsub_v1.subscriber.message import Message

MAX_OUTSTANDING_MESSAGES = 10
SHUTDOWN_SIGNALS = (signal.SIGTERM,)

logger = logging.getLogger(__name__)


def get_subscription_path() -> str:
    project_id = (
        os.getenv("PROJECT_ID") or os.getenv("GOOGLE_CLOUD_PROJECT") or ""
    ).strip()
    subscription_id = (os.getenv("SUBSCRIPTION_ID") or "").strip()
    missing = []

    if not project_id:
        missing.append("PROJECT_ID or GOOGLE_CLOUD_PROJECT")
    if not subscription_id:
        missing.append("SUBSCRIPTION_ID")
    if missing:
        raise ValueError(f"Missing required environment variable(s): {', '.join(missing)}")

    return f"projects/{project_id}/subscriptions/{subscription_id}"


def callback(message: Message) -> None:
    logger.info("Received Pub/Sub message id=%s", message.message_id)
    message.ack()


def stop_streaming_pull(
    streaming_pull_future: StreamingPullFuture,
) -> None:
    streaming_pull_future.cancel()
    try:
        streaming_pull_future.result()
    except CancelledError:
        pass


def consume(subscription_path: str) -> None:
    flow_control = pubsub_v1.types.FlowControl(max_messages=MAX_OUTSTANDING_MESSAGES)

    with pubsub_v1.SubscriberClient() as subscriber:
        streaming_pull_future = subscriber.subscribe(
            subscription_path,
            callback=callback,
            flow_control=flow_control,
        )
        logger.info("Listening for messages on %s", subscription_path)

        def request_shutdown(signum: int, _frame: FrameType | None) -> None:
            logger.info("Received signal %s; stopping subscriber", signum)
            streaming_pull_future.cancel()

        previous_handlers = {
            signum: signal.signal(signum, request_shutdown)
            for signum in SHUTDOWN_SIGNALS
        }

        try:
            try:
                streaming_pull_future.result()
            except KeyboardInterrupt:
                logger.info("Shutdown requested from keyboard")
                stop_streaming_pull(streaming_pull_future)
            except CancelledError:
                logger.info("Subscriber stopped")
        finally:
            for signum, handler in previous_handlers.items():
                signal.signal(signum, handler)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    consume(get_subscription_path())


if __name__ == "__main__":
    main()

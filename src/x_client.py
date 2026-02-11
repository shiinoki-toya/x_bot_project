"""X (Twitter) API v2 client using tweepy."""
import tweepy
from loguru import logger
from src.config import settings


class XClient:
    """Client for posting to X (Twitter) via API v2."""

    def __init__(self):
        self._client = None

    def _get_client(self) -> tweepy.Client:
        """Get or create the tweepy Client (lazy initialization)."""
        if self._client is None:
            if not all([
                settings.X_API_KEY,
                settings.X_API_SECRET,
                settings.X_ACCESS_TOKEN,
                settings.X_ACCESS_TOKEN_SECRET,
            ]):
                raise ValueError(
                    "X API credentials not configured. "
                    "Set X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, "
                    "X_ACCESS_TOKEN_SECRET in .env"
                )

            self._client = tweepy.Client(
                consumer_key=settings.X_API_KEY,
                consumer_secret=settings.X_API_SECRET,
                access_token=settings.X_ACCESS_TOKEN,
                access_token_secret=settings.X_ACCESS_TOKEN_SECRET,
            )
            logger.info("X API client initialized")

        return self._client

    def post_tweet(self, text: str) -> dict:
        """
        Post a tweet to X.

        Args:
            text: Tweet text (max 280 characters).

        Returns:
            API response data.

        Raises:
            ValueError: If text exceeds 280 characters.
            tweepy.TweepyException: If API call fails.
        """
        if len(text) > 280:
            raise ValueError(
                f"Tweet text exceeds 280 characters ({len(text)} chars). "
                f"Please shorten the text."
            )

        client = self._get_client()

        try:
            response = client.create_tweet(text=text)
            tweet_id = response.data["id"]
            logger.info(f"Tweet posted successfully: ID={tweet_id}")
            logger.debug(f"Tweet content: {text[:50]}...")
            return response.data
        except tweepy.TweepyException as e:
            logger.error(f"Failed to post tweet: {e}")
            raise

    def post_thread(self, texts: list[str]) -> list[dict]:
        """
        Post a thread (multiple tweets in reply chain).

        Args:
            texts: List of tweet texts.

        Returns:
            List of API response data for each tweet.
        """
        results = []
        reply_to_id = None

        for i, text in enumerate(texts):
            if len(text) > 280:
                raise ValueError(
                    f"Tweet {i+1} exceeds 280 characters ({len(text)} chars)."
                )

            client = self._get_client()

            try:
                response = client.create_tweet(
                    text=text,
                    in_reply_to_tweet_id=reply_to_id,
                )
                tweet_data = response.data
                reply_to_id = tweet_data["id"]
                results.append(tweet_data)
                logger.info(
                    f"Thread tweet {i+1}/{len(texts)} posted: ID={reply_to_id}"
                )
            except tweepy.TweepyException as e:
                logger.error(f"Failed to post thread tweet {i+1}: {e}")
                raise

        return results

    def dry_run(self, text: str) -> None:
        """
        Print tweet without posting (for testing).

        Args:
            text: Tweet text to preview.
        """
        char_count = len(text)
        status = "✅ OK" if char_count <= 280 else "❌ TOO LONG"

        print(f"\n{'='*50}")
        print(f"🐦 DRY RUN ({char_count}/280 chars) {status}")
        print(f"{'='*50}")
        print(text)
        print(f"{'='*50}\n")


import nltk

def pytest_configure(config):
    """
    Ensure VADER lexicon is available for Agent 3 tests when running on CI
    outside the container. This is a no-op if already present.
    """
    try:
        nltk.data.find('sentiment/vader_lexicon.zip')
    except LookupError:
        nltk.download('vader_lexicon')

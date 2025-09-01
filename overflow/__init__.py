import logging
import os

logger = logging.getLogger(__name__)
logging.basicConfig(
    filename = os.environ.get('LOG_FILE_NAME'),
    format='%(asctime)s - %(levelname)s : %(message)s',
    level=logging.ERROR,
    encoding='utf-8',
)
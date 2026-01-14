import logging
import sys
import os

def setup_logger(name: str):
    # 1. Ensure logs directory exists
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_file_path = os.path.join(log_dir, "app.log")

    # 2. Correct formatting string
    # We use 'format' (the standard keyword) instead of 'log_format'
    # Added %(filename)s to show the file name and %(lineno)d for the line number
    fmt_str = '%(asctime)s - %(name)s - [%(filename)s:%(lineno)d] - %(levelname)s - %(message)s'

    # 3. Apply Configuration
    # We use force=True to ensure that if the logger was already initialized 
    # (common in Streamlit), it overwrites with our new settings.
    logging.basicConfig(
        level=logging.INFO,
        format=fmt_str,
        handlers=[
            logging.FileHandler(log_file_path, mode='w'),
            logging.StreamHandler(sys.stdout)
        ],
        force=True  # This prevents the 'already configured' issue
    )
    
    logger = logging.getLogger(name)
    return logger
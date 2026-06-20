import os
import sys

from core.wsgi import application

# import sys
# import os
# import site
# import logging
# from datetime import datetime

# # ---- Virtualenv setup ----
# VENV_PATH = '/home/bscic/public_html/certification.bscic.com/venv'
# site.addsitedir(os.path.join(VENV_PATH, 'lib/python3.8/site-packages'))

# # ---- Django project setup ----
# sys.path.insert(0, '/home/bscic/public_html/certification.bscic.com/')
# os.environ['DJANGO_SETTINGS_MODULE'] = 'core.settings'

# # ---- Live output log setup ----
# PROJECT_DIR = '/home/bscic/public_html/certification.bscic.com'
# log_path = os.path.join(PROJECT_DIR, 'live_output.log')

# # Open file in append mode with line buffering
# log_file = open(log_path, 'a+', buffering=1)

# # Custom print function to include timestamp
# def log_print(*args, **kwargs):
#     """Prints with datetime prefix and flushes immediately."""
#     timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
#     print(timestamp, *args, **kwargs, file=log_file, flush=True)

# # Redirect stdout/stderr to the log file
# sys.stdout = log_file
# sys.stderr = log_file

# # Line buffering for immediate write
# if hasattr(sys.stdout, "reconfigure"):
#     sys.stdout.reconfigure(line_buffering=True)

# # ---- Configure logging ----
# logging.basicConfig(
#     level=logging.DEBUG,
#     format="%(asctime)s [%(levelname)s] %(message)s",
#     handlers=[logging.StreamHandler(log_file)]
# )

# # ---- Load Django ----
# from django.core.wsgi import get_wsgi_application
# application = get_wsgi_application()

# # ---- Log startup ----
# # log_print("Django Passenger app started successfully.")

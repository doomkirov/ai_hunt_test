import logging
from logging.handlers import RotatingFileHandler
import os

from settings import settings

APP_NAME = 'ai_hunt_test'
log_dir = '/logs'
os.makedirs(log_dir, exist_ok=True)
WORKER = os.getenv('WORKER_NAME', 'based')
log_filename = f'{WORKER}_app.log'
log_path = os.path.join(log_dir, log_filename)

# Формат логов
formatter = logging.Formatter(
    '%(levelname)s - %(asctime)s - %(filename)s:%(lineno)d - %(funcName)s()\n     %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)

# Обработчик с ротацией по размеру
file_handler = RotatingFileHandler(
    filename=os.path.join(log_dir, log_path),
    maxBytes=1 * 1024 * 1024,  # 1 МБ
    backupCount=7,  # хранить 7 старых файлов
    encoding='utf-8',
    delay=False,
)
file_handler.setFormatter(formatter)
file_handler.flush = file_handler.stream.flush  # type: ignore[method-assign]

# --- Консольный обработчик ---
console_handler = logging.StreamHandler()
console_handler.setLevel(settings.LOG_LEVEL)
console_formatter = logging.Formatter(
    '%(levelname)s - %(asctime)s - %(name)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S'
)
console_handler.setFormatter(console_formatter)

# --- Общий логгер ---
logger = logging.getLogger(APP_NAME)
logger.setLevel(settings.LOG_LEVEL)
logger.addHandler(file_handler)
logger.addHandler(console_handler)
logger.propagate = False  # чтобы логи не дублировались в root

# --- Подключаем логгеры uvicorn (FastAPI) ---
for uvicorn_logger_name in ('uvicorn', 'uvicorn.error', 'uvicorn.access'):
    uv_logger = logging.getLogger(uvicorn_logger_name)
    uv_logger.setLevel(settings.LOG_LEVEL)
    uv_logger.addHandler(file_handler)
    uv_logger.addHandler(console_handler)
    uv_logger.propagate = False

# Пример записи
logger.info(
    f'Логгер для воркера "{WORKER}" успешно инициализирован. Лог-файл: {log_path}'
)

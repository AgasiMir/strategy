import logging


def configure_logging(level: int = logging.INFO) -> None:
    """Настраивает корневой логгер.

    Вызывается один раз из точки входа приложения (например, в ``__main__``),
    а не при импорте модуля — чтобы импорт не менял глобальную конфигурацию.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def get_logger(name: str) -> logging.Logger:
    """Возвращает логгер с указанным именем.

    Имя следует передавать как ``__name__`` вызывающего модуля, тогда в логах
    будет видно, из какого модуля пришло сообщение.
    """
    return logging.getLogger(name)

import logging

import allure_commons

from config.logger import get_logger

logger = get_logger("steps")

MAIN_STEP_DEPTH = 2


class AllureStepLogger:

    def __init__(self) -> None:
        self.titles: dict[str, str] = {}
        self.depth = 0

    def reset(self) -> None:
        self.titles.clear()
        self.depth = 0

    @allure_commons.hookimpl
    def start_step(self, uuid, title, params) -> None:
        logger.log(self._level(), "%sШаг: %s", self._indent(), title)
        self.titles[uuid] = title
        self.depth += 1

    @allure_commons.hookimpl
    def stop_step(self, uuid, exc_type, exc_val, exc_tb) -> None:
        self.depth = max(self.depth - 1, 0)
        title = self.titles.pop(uuid, "")
        if exc_type is not None:
            logger.error(
                "%sШаг не выполнен: %s — %s: %s",
                self._indent(), title, exc_type.__name__, str(exc_val).split("\n")[0],
            )

    def _level(self) -> int:
        return logging.INFO if self.depth < MAIN_STEP_DEPTH else logging.DEBUG

    def _indent(self) -> str:
        return "  " * self.depth

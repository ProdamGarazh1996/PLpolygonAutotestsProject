import json
from typing import Any, Optional, Sequence

import allure
import psycopg
from psycopg.rows import dict_row

from config.logger import get_logger, shorten

logger = get_logger("db")


class DbClient:
    def __init__(
        self,
        host: str,
        port: int,
        dbname: str,
        user: str,
        password: str,
        connect_timeout: int = 10,
    ):
        logger.info("Подключение к БД %s:%s/%s под пользователем %s", host, port, dbname, user)
        try:
            self.connection = psycopg.connect(
                host=host,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=connect_timeout,
                autocommit=True,
                row_factory=dict_row,
            )
        except psycopg.Error as error:
            logger.exception("Не удалось подключиться к БД: %s", error)
            raise

    def fetch_all(
        self,
        query: str,
        params: Optional[Sequence[Any]] = None,
        title: str = "Выполнить SQL-запрос",
    ) -> list[dict[str, Any]]:
        with allure.step(title):
            allure.attach(
                f"{query}\n\nПараметры: {list(params or [])}",
                name="SQL",
                attachment_type=allure.attachment_type.TEXT,
            )
            logger.debug("SQL: %s | параметры: %s", " ".join(query.split()), list(params or []))
            try:
                with self.connection.cursor() as cursor:
                    cursor.execute(query, params)
                    rows = cursor.fetchall()
            except psycopg.Error as error:
                logger.exception("Ошибка выполнения SQL-запроса «%s»: %s", title, error)
                raise
            logger.debug("Результат: строк %s: %s", len(rows), shorten(json.dumps(rows, ensure_ascii=False, default=str)))
            allure.attach(
                json.dumps(rows, ensure_ascii=False, indent=2, default=str),
                name=f"Результат: строк {len(rows)}",
                attachment_type=allure.attachment_type.JSON,
            )
        return rows

    def fetch_one(
        self,
        query: str,
        params: Optional[Sequence[Any]] = None,
        title: str = "Выполнить SQL-запрос",
    ) -> Optional[dict[str, Any]]:
        rows = self.fetch_all(query, params, title)
        return rows[0] if rows else None

    def get_house(self, house_id: int) -> Optional[dict[str, Any]]:
        return self.fetch_one(
            "SELECT id, floor_count, price FROM house WHERE id = %s",
            (house_id,),
            f"Получить дом {house_id} из таблицы house",
        )

    def get_parking_places(self, house_id: int) -> list[dict[str, Any]]:
        return self.fetch_all(
            "SELECT id, is_warm, is_covered, places_count FROM parking_place WHERE house_id = %s ORDER BY id",
            (house_id,),
            f"Получить парковочные места дома {house_id} из таблицы parking_place",
        )

    def get_person(self, person_id: int) -> Optional[dict[str, Any]]:
        return self.fetch_one(
            "SELECT id, first_name, second_name, age, sex, money, house_id FROM person WHERE id = %s",
            (person_id,),
            f"Получить пользователя {person_id} из таблицы person",
        )

    def get_house_lodgers(self, house_id: int) -> list[dict[str, Any]]:
        return self.fetch_all(
            "SELECT id, first_name, second_name, age, sex, money FROM person WHERE house_id = %s ORDER BY id",
            (house_id,),
            f"Получить жильцов дома {house_id} из таблицы person",
        )

    def get_user_cars(self, user_id: int) -> list[dict[str, Any]]:
        return self.fetch_all(
            """
            SELECT car.id, engine_type.type_name AS "engineType", car.mark, car.model, car.price
            FROM car
            LEFT JOIN engine_type ON engine_type.id = car.engine_type_id
            WHERE car.person_id = %s
            ORDER BY car.id
            """,
            (user_id,),
            f"Получить автомобили пользователя {user_id} из БД",
        )

    def close(self) -> None:
        self.connection.close()

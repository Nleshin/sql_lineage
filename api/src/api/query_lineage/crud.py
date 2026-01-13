from pathlib import Path
import uuid
from typing import List, Any, Literal, Dict, Optional, Set

from sqlalchemy import select, Result, text
from sqlalchemy.orm import Session

from queue import Queue

from src.api.query_lineage import schema
from src.parsing_module import model



class LineageMaker:
    _LINEAGE_STMT: Optional[Dict[Literal["general_info", "links"], str]] = None

    def __new__(cls, *args, **kwargs):

        if not cls._LINEAGE_STMT:
            cls._LINEAGE_STMT = cls._get_lineage_raw_stmt()
        return super().__new__(cls)

    def __init__(self, query_id: uuid.UUID, session: Session):

        self.query_id: uuid.UUID = query_id
        self.session: Session = session
        self.objects_queue = Queue()
        self.objects: Dict[uuid.UUID, schema.BlockInfo] = {}
        self.processed_objects: Set[uuid.UUID] = set()

    @classmethod
    def _get_lineage_raw_stmt(cls) -> Dict[Literal["general_info", "links"], str]:

        stmt: dict = {}

        for name in ("general_info", "links"):
            with open(file=f"{Path(__file__).parent}/raw_stmt/{name}.sql", mode="r", encoding="UTF-8") as file:
                stmt[name] = file.read()

        return stmt

    async def make_lineage(self) -> Dict[uuid.UUID, schema.BlockInfo]:

        # Получаем ID "Основного запроса"
        self.objects_queue.put(await self._get_main_query_id())

        # Пробегаемся по каждому объекту от конца к началу
        while not self.objects_queue.empty():
            block_id = self.objects_queue.get()
            general_info = await self._get_general_info(block_id=block_id)
            links = None

            if general_info.unions:
                for union_id in general_info.unions:
                    self.objects_queue.put(union_id)
                    self.processed_objects.add(union_id)
            else:
                links = await self._get_links(block_id=block_id)
                for link in links:
                    if link.source_columns_info:
                        for column in link.source_columns_info:
                            if column.object_id not in self.processed_objects:
                                self.objects_queue.put(column.object_id)
                                self.processed_objects.add(column.object_id)

            self.objects[general_info.id] = schema.BlockInfo(general_info=general_info, links=links)
            self.processed_objects.add(block_id)

        return self.objects

    async def _get_main_query_id(self) -> uuid.UUID:
        main_query_id_stmt = select(model.query_info_object.c.id).where(model.query_info_object.c.query_id == self.query_id, model.query_info_object.c.object_type == "Основной запрос")
        main_query_id: Result[Any] = await self.session.execute(main_query_id_stmt)
        main_query_id: uuid.UUID = main_query_id.tuples().first()[0]
        return main_query_id

    async def _get_general_info(self, block_id: uuid.UUID) -> schema.GeneralInfo:
        response = await self.session.execute(text(self._LINEAGE_STMT["general_info"].format(block_id=block_id)))
        general_info = schema.GeneralInfo(**response.mappings().first())
        return general_info

    async def _get_links(self, block_id: uuid.UUID) -> List[schema.Links]:
        response = await self.session.execute(text(self._LINEAGE_STMT["links"].format(block_id=block_id)))
        return [schema.Links(**link) for link in response.mappings().all()]

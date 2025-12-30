import uuid

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from src.api.query_lineage import crud, schema
from src.setting.database import get_async_session
from src.setting.schema import Status

query_lineage_router = APIRouter(
    prefix="/query_lineage",
    tags=["QueryLineage"]
)


@query_lineage_router.get(path="/lineage/{query_id}",
                          response_model=schema.ValidateCommonResponse,
                          description="""
    **Получение Lineage по запросу**

    :param query_id: ID запроса, который ранее был распарсен.

    :return Lineage по запросу.
    """)
async def make_lineage(query_id: uuid.UUID, session: Session = Depends(get_async_session)):
    # try:
    lineage_maker = crud.LineageMaker(query_id=query_id, session=session)
    lineage = await lineage_maker.make_lineage()
    return schema.ValidateCommonResponse(data=lineage, status=Status.SUCCESS_STATUS, detail=f"Lineage по запросу с ID={query_id} успешно построен!")
    # except Exception as e:
    #     raise HTTPException(status_code=400, detail=f"Не удалось построить Lineage по запросу с ID={query_id}! Ошибка: {e}")
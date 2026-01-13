from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.parsing.router import parsing_router
from src.api.query_info.router import query_info_router
from src.api.query_validate.router import query_validate_router
from src.api.query_lineage.router import query_lineage_router
# import socket
import uvicorn

app = FastAPI(title="Парсинг SQL скрипта")
# app = FastAPI(title="Парсинг SQL скрипта", root_path="/sql_parsing")

origins = [
    "http://localhost:3000",
    "http://srvtst03599:4000",
    "http://srvtst03599:4003",
    "https://dwh/data_catalog",
    "http://dwh/data_catalog",
    "https://dwh",
    "http://dwh",
    "http://dwh-tools:4000",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(parsing_router)
app.include_router(query_info_router)
app.include_router(query_validate_router)
app.include_router(query_lineage_router)

if __name__ == "__main__":

    # env = "Test"
    # if socket.gethostname().lower() == "srvtst03599":
    #     env = "PROD"

    uvicorn.run(app,
                host="0.0.0.0",
                port=8006, )

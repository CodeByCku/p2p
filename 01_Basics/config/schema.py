from typing import Literal
from pydantic import BaseModel
from typing import List

class Colors(BaseModel):
    green: str
    blue: str
    yellow: str
    gray: str
    red: str
    end: str

class Server(BaseModel):
    host: str
    port: int

class Config(BaseModel):
    colors: Colors
    server: Server

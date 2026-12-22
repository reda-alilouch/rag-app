from pydantic import BaseModel

class PushRequest(BaseModel):
    do_reset: bool = False
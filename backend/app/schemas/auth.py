from pydantic import BaseModel

class TokenOut(BaseModel):
    access_token:str
    token_type:str
    role:str
    ho_ten:str |None=None
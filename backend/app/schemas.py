from pydantic import BaseModel,Field
class ChatRequest(BaseModel):
    question:str=Field(min_length=1,max_length=4000)
    session_id:str='web'
    language:str|None=None
class GraphRelationRequest(BaseModel): source:str; relation:str; target:str
class GraphNodeRequest(BaseModel): name:str; description:str=''
class ScaleRequest(BaseModel):
    symptoms:list[str]=[]
    functional_impact:int=Field(default=0,ge=0,le=3)
    urinary_impact:int=Field(default=0,ge=0,le=3)
    bowel_impact:int=Field(default=0,ge=0,le=3)
    sexual_impact:int=Field(default=0,ge=0,le=3)
class ConfigRequest(BaseModel):
    enabled:bool
    base_url:str
    model:str
    temperature:float=Field(default=.65,ge=0,max=1)
    api_key:str=''

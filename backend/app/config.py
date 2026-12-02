from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name:str='POP AI Health Education'
    backend_port:int=8000
    neo4j_uri:str='bolt://neo4j:7687'
    neo4j_user:str='neo4j'
    neo4j_password:str='pop_neo4j_2026'
    mysql_host:str='mysql'
    mysql_port:int=3306
    mysql_user:str='pop'
    mysql_password:str='pop_mysql_2026'
    mysql_database:str='pop_system'
    llm_enabled:bool=False
    llm_base_url:str='https://api.openai.com/v1'
    llm_api_key:str=''
    llm_model:str=''
    llm_temperature:float=0.65
    cors_origins:str='http://localhost:5173'
    max_history_turns:int=8
    max_evidence_items:int=8
    min_answer_zh:int=220
    min_answer_en:int=350
    admin_username:str='admin'
    admin_password:str='ChangeMe_123!'
    model_config=SettingsConfigDict(env_file='.env',extra='ignore')
    @property
    def cors_list(self): return [x.strip() for x in self.cors_origins.split(',') if x.strip()]

@lru_cache
def get_settings(): return Settings()

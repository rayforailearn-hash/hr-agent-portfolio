"""
    应用程序配置设置
"""
from logging import Formatter
from pathlib import Path
from typing import List, Optional
from urllib.parse import quote
from pydantic import field_validator, model_validator, Field
from pydantic_settings import BaseSettings


DEFAULT_LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


class Settings(BaseSettings):
    """应用程序设置"""

    # 基本应用设置
    PROJECT_NAME: str = "HR Agent"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # API设置
    API_V1_STR: str = "/api/v1"

    # 安全设置
    SECRET_KEY: str = Field(min_length=32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8天

    # CORS设置
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v):
        """组装CORS源"""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # 数据库设置
    DATABASE_URL: str = ""
    DATABASE_HOST: str = "127.0.0.1"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "hr_agent"
    DATABASE_USER: str = "hr_agent_user"
    DATABASE_PASSWORD: str = ""
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    @model_validator(mode="after")
    def configure_database_url(self):
        if not self.DATABASE_URL:
            if not self.DATABASE_PASSWORD:
                raise ValueError("Set DATABASE_PASSWORD or DATABASE_URL.")
            user = quote(self.DATABASE_USER, safe="")
            password = quote(self.DATABASE_PASSWORD, safe="")
            name = quote(self.DATABASE_NAME, safe="")
            self.DATABASE_URL = (
                f"postgresql://{user}:{password}@"
                f"{self.DATABASE_HOST}:{self.DATABASE_PORT}/{name}"
            )
        return self

    # 远程服务配置
    HR_SERVICE_HOST: str = "127.0.0.1"
    HR_SERVICE_PORT: int = 8080
    HR_SERVICE_APIKEY: str = ""

    @property
    def DATABASE_NAME_FROM_URL(self) -> str:
        """从DATABASE_URL中提取数据库名称"""
        if "/" in self.DATABASE_URL:
            return self.DATABASE_URL.split("/")[-1]
        return self.DATABASE_NAME

    # 向量数据库设置
    VECTOR_DIMENSION: int = 1536  # 通义千问 text-embedding-v1维度


    # LLM设置
    LLM_API_KEY: Optional[str] = None
    LLM_BASE_URL: Optional[str] = None
    LLM_MODEL: str = "qwen-max"

    # 嵌入设置
    EMBEDDING_API_KEY: Optional[str] = None
    EMBEDDING_BASE_URL: Optional[str] = None
    EMBEDDING_MODEL: str = "text-embedding-v1"

    # Qwen设置
    QWEN_API_KEY: Optional[str] = None
    QWEN_MODEL: str = "gte-rerank-v2"  # 默认Qwen重排模型

    # 文件上传设置
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "uploads"

    # Dify 工作流配置
    DIFY_BASE_URL: str = ""
    DIFY_API_KEY: str = ""
    DIFY_USER_ID: str = "hr-agent-user"

    # 重排设置
    RERANK_ENABLED: bool = False
    RERANK_TOP_K: int = 10  # 需要重排的候选项数量
    RERANK_FINAL_K: int = 10  # 重排后的最终结果数量

    # 查询改写设置
    KB_QUERY_ENHANCE_ENABLED: bool = True  # 启用查询改写功能
    KB_QUERY_EXPANSION_MAX_TERMS: int = 6  # 查询扩展最大术语数量

    # RAG 分数组合权重设置
    RAG_CONTENT_WEIGHT: float = 0.7  # 向量相似度权重
    RAG_TEXT_WEIGHT: float = 0.3  # 文本匹配权重
    RAG_MIN_SIMILARITY_SCORE: float = 0  # 低于该阈值的检索结果将被过滤

    # 上下文设置
    CONTEXT_LIMIT: int = Field(10, description="要检索的上下文文档数量")  # 要检索的上下文文档数量

    # 日志设置
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = DEFAULT_LOG_FORMAT

    @field_validator("LOG_FORMAT")
    @classmethod
    def validate_log_format(cls, value: str) -> str:
        try:
            Formatter(value)
        except ValueError:
            # Shared development environments may export values such as "json".
            return DEFAULT_LOG_FORMAT
        return value

    # 远程服务请求/响应日志设置
    REMOTE_SERVICE_LOG_ENABLED: bool = False  # 是否输出远程服务请求/响应详情

    model_config = {
        "env_file": Path(__file__).parent.parent.parent / ".env",  # 正确的.env文件路径
        "case_sensitive": True,
        "env_ignore_empty": True,
        "extra": "ignore"
    }


settings = Settings()

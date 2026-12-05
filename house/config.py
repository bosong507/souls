"""
配置文件
从环境变量读取配置，如果没有则使用默认值
生产环境必须设置环境变量
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent / '.env')
except ImportError:
    pass

class Config:
    # Flask密钥（生产环境必须更改）
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your_super_secret_key_here_change_in_production')
    
    # DeepSeek API配置（未配置 Dify 工作流时可作备用）
    # 密钥只从环境变量 / .env 读取；不要把真实 Key 写进代码或提交到仓库
    DEEPSEEK_API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
    DEEPSEEK_API_URL = 'https://api.deepseek.com/v1/chat/completions'

    # Dify：同一套 Base URL + API Key；模式需与控制台应用类型一致（见 DIFY_API_MODE）
    # 云服务用 https://api.dify.ai；自建实例在 .env 里配置内网地址（如 http://192.168.x.x）
    DIFY_BASE_URL = os.environ.get('DIFY_BASE_URL', 'https://api.dify.ai').rstrip('/')
    # 兼容旧名 DIFY_WORKFLOW_API_KEY
    DIFY_API_KEY = os.environ.get('DIFY_API_KEY', os.environ.get('DIFY_WORKFLOW_API_KEY', ''))
    # chat = 对话/助手应用 → /v1/chat-messages；workflow = 工作流应用 → /v1/workflows/run
    DIFY_API_MODE = os.environ.get('DIFY_API_MODE', 'chat').strip().lower()
    DIFY_WORKFLOW_API_KEY = DIFY_API_KEY  # 兼容 ai_service 旧引用
    # 工作流开始节点的输入变量名（与 Dify 画布中变量名一致，常见为 query）
    DIFY_WORKFLOW_INPUT_KEY = os.environ.get('DIFY_WORKFLOW_INPUT_KEY', 'query')
    # 若设置，则只取 outputs 中该键；否则取 outputs 中第一个字符串字段
    DIFY_WORKFLOW_OUTPUT_KEY = os.environ.get('DIFY_WORKFLOW_OUTPUT_KEY', '')
    # Dify blocking 请求：连接超时（秒）与读取超时（秒）；大模型慢时适当增大读取超时
    DIFY_HTTP_CONNECT_TIMEOUT = float(os.environ.get('DIFY_HTTP_CONNECT_TIMEOUT', '15'))
    DIFY_HTTP_READ_TIMEOUT = float(os.environ.get('DIFY_HTTP_READ_TIMEOUT', '300'))
    # 为 true 时在 query 末尾追加「简短、勿展示思考过程」类说明，减轻 DeepSeek-R1 等推理模型耗时
    DIFY_BRIEF_REPLY = os.environ.get('DIFY_BRIEF_REPLY', 'true').strip().lower() in ('1', 'true', 'yes', 'on')

    # 数据库配置
    DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')
    
    # 调试模式（生产环境应设置为False）
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'


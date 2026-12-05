"""AI 服务模块：Dify 优先，DeepSeek 兜底。

对外入口为 ask_openai()：
1. 预处理问题（寒暄引导 + 简短回答提示）；
2. 按 DIFY_API_MODE 调用 Dify 的对话型或工作流型应用；
3. 未配置密钥或调用失败时降级到 DeepSeek。

分层约定：
- ask_dify_chat()       取得回答返回文本；未配置密钥或请求异常返回 None。
- ask_dify_workflow()   取得回答返回文本；工作流自身报错返回错误提示；
                        未配置密钥或请求异常返回 None。
- 返回 None 统一表示「本层失败，可降级」，由 ask_openai() 决定后续动作。
"""
from __future__ import annotations

import re
from typing import Any

import requests

from config import Config

# ── Dify 端点（导入时按 Config 计算一次） ─────────────────────────────
DIFY_CHAT_URL = f"{Config.DIFY_BASE_URL}/v1/chat-messages"
DIFY_WORKFLOW_URL = f"{Config.DIFY_BASE_URL}/v1/workflows/run"

# ── 请求参数 ──────────────────────────────────────────────────────────
_DIFY_USER = "house-web"
_CHAT_TIMEOUT = (5, 15)  # 对话型：连接 5 秒 / 读取 15 秒
_DEEPSEEK_TIMEOUT = 90
_DEEPSEEK_MODEL = "deepseek-chat"
_DEEPSEEK_MAX_TOKENS = 1024
_DEEPSEEK_SYSTEM_PROMPT = (
    "你是一个友好的智能助手，回答简短直接，避免长篇推理；"
    "可回答日常寒暄与各类常见问题。"
)

# ── 用户可读提示 ──────────────────────────────────────────────────────
# 前两条为前缀，需拼接具体原因；文案与前端既有提示保持一致
_MSG_DIFY_ERROR = "AI服务返回异常："
_MSG_DIFY_UNAVAILABLE = "AI服务暂时不可用："
_MSG_UNAVAILABLE = "AI服务暂时不可用，请稍后再试"

# ── 寒暄/短问候识别 ───────────────────────────────────────────────────
# 避免被 Dify 侧「只答专业题」类提示词误伤
_GREETING_LINE = re.compile(
    r"^[\s]*("
    r"你好呀|您好呀|你好|您好|嗨|哈喽|在吗|在么|早上好|中午好|下午好|晚上好|"
    r"hi|hello|hey|thanks|thank you|bye|再见|拜拜|谢谢|多谢"
    r")[\s!！。.?？~～]*$",
    re.I,
)
_GREETING_PREFIXES = ("你好", "您好", "嗨", "hi", "hello")
_QUESTION_MARKERS = ("？", "?", "什么", "怎么")
_SMALLTALK_MAX_LEN = 12  # 超过此长度不再按寒暄处理


def _log(message: str) -> None:
    """统一日志出口，便于日后替换为 logging。"""
    print(f"[AI] {message}")


def _dify_api_key() -> str:
    """已配置的 Dify API Key（去除首尾空白）。"""
    return (Config.DIFY_API_KEY or "").strip()


def _dify_timeout() -> tuple[float, float]:
    """工作流请求超时 (连接秒, 读取秒)，避免 blocking 等模型时被过早截断。"""
    return (Config.DIFY_HTTP_CONNECT_TIMEOUT, Config.DIFY_HTTP_READ_TIMEOUT)


def _workflow_input_key() -> str:
    """工作流开始节点的输入变量名（与 Dify 画布中的变量名一致）。"""
    return Config.DIFY_WORKFLOW_INPUT_KEY or "query"


def _is_greeting_or_smalltalk(text: str) -> bool:
    """判断输入是否为简单寒暄（而非真正的提问）。"""
    content = (text or "").strip()
    if not content:
        return False
    if _GREETING_LINE.match(content):
        return True
    # 很短且无明确「问句」倾向时，按寒暄处理
    if len(content) <= _SMALLTALK_MAX_LEN and not any(m in content for m in _QUESTION_MARKERS):
        return content.startswith(_GREETING_PREFIXES)
    return False


def _query_for_model(user_text: str) -> str:
    """对寒暄类输入加一句引导，让模型正常接话而非拒答。"""
    if not _is_greeting_or_smalltalk(user_text):
        return user_text
    return (
        f"{user_text.strip()}\n\n"
        "【请用一两句自然、友好的中文直接回应上面的寒暄，像日常对话一样；不要拒答，也不要只复述产品说明。】"
    )


def _append_brief_instruction(text: str) -> str:
    """减轻「深度思考 / 推理链」带来的长时间等待：要求短答、不输出思考过程。"""
    if not getattr(Config, "DIFY_BRIEF_REPLY", True):
        return text
    return (
        f"{text.rstrip()}\n\n"
        "【请直接给出最终回答，全文约200字以内；不要输出思考过程、不要分步推理、不要重复系统自我介绍。】"
    )


def _prepare_query(question: str) -> str:
    """组装最终发给模型的 query：寒暄引导 + 简短回答提示。"""
    return _append_brief_instruction(_query_for_model(question))


def _dify_post(
    url: str,
    api_key: str,
    body: dict[str, Any],
    timeout: tuple[float, float] | float,
) -> requests.Response:
    """向 Dify 发起 blocking POST 请求。"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    return requests.post(url, headers=headers, json=body, timeout=timeout)


def _dify_error_message(payload: Any, resp: requests.Response) -> str:
    """从错误响应中取出可读原因，取不到时退回原始响应体。"""
    if isinstance(payload, dict):
        return str(payload.get("message") or payload.get("code") or resp.text)
    return resp.text


def _extract_workflow_answer(payload: Any) -> tuple[str | None, str | None]:
    """从 Dify 工作流 blocking 响应中解析文本结果，返回 (文本, 错误原因)。"""
    error = payload.get("message") or payload.get("code")
    if error and not payload.get("data"):
        return None, str(error)

    inner = payload.get("data") or {}
    if isinstance(inner, dict) and inner.get("status") == "failed":
        return None, inner.get("error") or "工作流执行失败"

    outputs = inner.get("outputs") if isinstance(inner, dict) else None
    if not isinstance(outputs, dict):
        return None, "工作流未返回 outputs"

    output_key = (Config.DIFY_WORKFLOW_OUTPUT_KEY or "").strip()
    if output_key and output_key in outputs:
        value = outputs[output_key]
        return (str(value).strip() if value is not None else None), None

    for value in outputs.values():
        if isinstance(value, str) and value.strip():
            return value.strip(), None
    return None, "工作流 outputs 中无可用文本"


def ask_dify_chat(question: str) -> str | None:
    """对话型 / 助手型应用：POST /v1/chat-messages（blocking）。"""
    api_key = _dify_api_key()
    if not api_key:
        return None

    body = {
        "inputs": {},
        "query": question,
        "response_mode": "blocking",
        "user": _DIFY_USER,
    }
    try:
        _log(f"发送请求到 Dify: {DIFY_CHAT_URL}")
        resp = _dify_post(DIFY_CHAT_URL, api_key, body, _CHAT_TIMEOUT)
        _log(f"收到响应，状态码: {resp.status_code}")
        payload = resp.json()
        _log(f"响应内容: {payload}")
        if resp.status_code >= 400:
            _log(f"Dify 服务返回错误: {_dify_error_message(payload, resp)}")
            return None
    except requests.ConnectionError as e:
        _log(f"Dify 服务连接失败: {e!s}")
        return None
    except requests.Timeout as e:
        _log(f"Dify 服务超时: {e!s}")
        return None
    except requests.RequestException as e:
        _log(f"Dify 服务请求异常: {e!s}")
        return None

    answer = payload.get("answer")
    if isinstance(answer, str) and answer.strip():
        _log("Dify 服务返回成功")
        return answer.strip()
    _log("Dify 服务未返回有效回答")
    return None


def ask_dify_workflow(question: str) -> str | None:
    """工作流型应用：POST /v1/workflows/run（blocking）。

    返回文本答案；工作流自身报错时返回可直接展示的错误提示；
    未配置密钥或请求异常时返回 None，由调用方决定是否降级。
    """
    api_key = _dify_api_key()
    if not api_key:
        return None

    body = {
        "inputs": {_workflow_input_key(): question},
        "response_mode": "blocking",
        "user": _DIFY_USER,
    }
    try:
        resp = _dify_post(DIFY_WORKFLOW_URL, api_key, body, _dify_timeout())
        payload = resp.json()
        if resp.status_code >= 400:
            return f"{_MSG_DIFY_ERROR}{_dify_error_message(payload, resp)}"
    except requests.RequestException as e:
        return f"{_MSG_DIFY_UNAVAILABLE}{e!s}"

    text, error = _extract_workflow_answer(payload)
    if error:
        return f"{_MSG_DIFY_ERROR}{error}"
    return text or _MSG_UNAVAILABLE


def _ask_deepseek(user_content: str) -> str:
    """DeepSeek 兜底通道；所有异常都转成用户可读提示。"""
    if not Config.DEEPSEEK_API_KEY:
        # 未配置密钥时不发无意义请求，直接返回降级提示
        return _MSG_UNAVAILABLE
    headers = {
        "Authorization": f"Bearer {Config.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": _DEEPSEEK_MODEL,
        "max_tokens": _DEEPSEEK_MAX_TOKENS,
        "messages": [
            {"role": "system", "content": _DEEPSEEK_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
    }
    try:
        resp = requests.post(
            Config.DEEPSEEK_API_URL,
            headers=headers,
            json=body,
            timeout=_DEEPSEEK_TIMEOUT,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        _log(f"DeepSeek 服务调用失败: {e!s}")
        return _MSG_UNAVAILABLE


def ask_openai(question: str) -> str:
    """已配置 DIFY_API_KEY 时按 DIFY_API_MODE 调用 Dify；失败则降级 DeepSeek。"""
    query = _prepare_query(question)

    if not _dify_api_key():
        _log("Dify API Key 未配置，使用 DeepSeek API")
        return _ask_deepseek(query)

    try:
        _log(f"使用 Dify API，模式: {Config.DIFY_API_MODE}")
        ask_dify = ask_dify_workflow if Config.DIFY_API_MODE == "workflow" else ask_dify_chat
        result = ask_dify(query)
    except Exception as e:
        _log(f"调用 Dify 服务时出错: {e!s}")
        _log("回退到 DeepSeek API")
        return _ask_deepseek(query)

    if result is not None:
        return result

    _log("Dify 服务未返回有效结果，回退到 DeepSeek API")
    return _ask_deepseek(query)

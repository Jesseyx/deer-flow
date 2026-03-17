# 问题记录

模型参数大不大没关系，上下文最好支持 256k

## 扩展能力

- support ddgs search

## ollama 相关

### Anthropic API

ollama anthropic api has bug for generate\_title when disable thinking
  - see https://github.com/ollama/ollama/pull/14755
  - 可以合并该修改，手动编译 ollama 解决

### OpenAI API

Generate title, follow-up questions, memory 默认关闭模型的推理和思考，ollama api reasoning_effort 只支持 ("high", "medium", "low", "none"), 框架设置 "minimal" 会报错，需要设置为 "none". 有个很有意思的讨论：https://github.com/ollama/ollama/pull/14821

* 修改文件：`backend/src/models/factory.py`
* 这里还有一个坑，create_chat_model 未传 name 时默认使用模型列表的第一个模型..., 也是服了

```python
def create_chat_model(name: str | None = None, thinking_enabled: bool = False, **kwargs) -> BaseChatModel:
   # ...

   config = get_app_config()
    if name is None:
        name = config.models[0].name
    model_config = config.get_model_config(name)

    # ...
    if not thinking_enabled and has_thinking_settings:
        if effective_wte.get("extra_body", {}).get("thinking", {}).get("type"):
            # OpenAI-compatible gateway: thinking is nested under extra_body
            kwargs.update({"extra_body": {"thinking": {"type": "disabled"}}})
            # kwargs.update({"reasoning_effort": "minimal"})
            # Set reasoning effort to none to disable reasoning when use ollama
            kwargs.update({"reasoning_effort": "none"})
        elif effective_wte.get("thinking", {}).get("type"):
            # Native langchain_anthropic: thinking is a direct constructor parameter
            kwargs.update({"thinking": {"type": "disabled"}})
    if not model_config.supports_reasoning_effort and "reasoning_effort" in kwargs:
        del kwargs["reasoning_effort"]

    # ...

```

## 参数配置相关

- `supports_reasoning_effort` 配置项影响前端页面显示**推理深度**下拉框
- 使用 `langchain_openai:ChatOpenAI` 时前端页面不显示思考内容，建议使用 `src.models.patched_deepseek:PatchedChatDeepSeek`
- `max_tokens: 32768` 如果不配置会导致输出被截断，阻塞流程
- 测试发现 openai 的调用方式模型幻觉比较严重
  - openai 系统提示词在 messages 中
  - anthropic 系统提示词在 system 中

## qwen 配置

```yaml
- name: qwen3.5:4b-openai
   display_name: Qwen 3.5 4B OpenAI
   use: src.models.patched_deepseek:PatchedChatDeepSeek
   model: qwen3.5:4b
   api_base: http://localhost:11434/v1/
   api_key: $OLLAMA_API_KEY
   supports_thinking: true
   supports_vision: true
   supports_reasoning_effort: true
   when_thinking_enabled:
   extra_body:
      thinking:
         type: enabled

- name: qwen3.5:4b-anthropic
   display_name: Qwen 3.5 4B Anthropic
   use: langchain_anthropic:ChatAnthropic
   model: qwen3.5:4b
   base_url: http://localhost:11434
   api_key: $OLLAMA_API_KEY
   supports_thinking: true
   supports_vision: true
   supports_reasoning_effort: true
   when_thinking_enabled:
   extra_body:
      thinking:
         type: enabled
```

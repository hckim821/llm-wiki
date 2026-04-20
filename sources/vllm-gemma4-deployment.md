---
title: Gemma 4 vLLM 배포 가이드
type: summary
tags: [vllm, gemma4, amd, rocm, docker, multimodal]
source: https://docs.vllm.ai/projects/recipes/en/latest/Google/Gemma4.html
updated: 2026-04-20
---

# Gemma 4 vLLM 배포 가이드

Google의 Gemma 4는 텍스트·이미지·오디오를 네이티브로 처리하는 통합 멀티모달 아키텍처다.
vLLM의 OpenAI 호환 API를 통해 구조적 사고(thinking), 함수 호출, 동적 비전 해상도를 지원한다.

---

## 지원 모델

| 모델 | 종류 | 파라미터 |
|------|------|---------|
| Gemma 4 E2B IT | Dense | 유효 2B |
| Gemma 4 E4B IT | Dense | 유효 4B |
| Gemma 4 31B IT | Dense | 31B |
| Gemma 4 26B-A4B IT | MoE | 전체 26B / 활성 4B |

지원 하드웨어: NVIDIA GPU, AMD GPU (MI300X/MI325X/MI350X/MI355X), Google Cloud TPU

---

## 설치

### NVIDIA CUDA

```bash
uv venv
source .venv/bin/activate
uv pip install -U vllm --pre \
  --extra-index-url https://wheels.vllm.ai/nightly/cu129 \
  --extra-index-url https://download.pytorch.org/whl/cu129 \
  --index-strategy unsafe-best-match
uv pip install transformers==5.5.0
```

### AMD ROCm

> 필수 조건: Python 3.12, ROCm 7.2.1, glibc ≥ 2.35 (Ubuntu 22.04+)

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install vllm --pre \
  --extra-index-url https://wheels.vllm.ai/rocm/nightly/rocm721 --upgrade
uv pip install transformers==5.5.0
```

### Docker 이미지

```bash
docker pull vllm/vllm-openai:gemma4        # NVIDIA CUDA 12.9
docker pull vllm/vllm-openai:gemma4-cu130  # NVIDIA CUDA 13.0
docker pull vllm/vllm-openai-rocm:gemma4   # AMD GPU (ROCm)
docker pull vllm/vllm-tpu:gemma4           # Google Cloud TPU
```

---

## 배포

### Single GPU 빠른 시작

```bash
vllm serve google/gemma-4-E4B-it \
  --max-model-len <n_of_tokens>
```

최대 컨텍스트: 131072 토큰

### Multi-GPU (NVIDIA)

**31B Dense 모델 (2× A100/H100, TP=2):**

```bash
vllm serve google/gemma-4-31B-it \
  --tensor-parallel-size 2 \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90
```

**26B MoE 모델 (1× A100/H100):**

```bash
vllm serve google/gemma-4-26B-A4B-it \
  --max-model-len 32768 \
  --gpu-memory-utilization 0.90
```

### AMD GPU — Docker (MI300X / MI325X / MI350X / MI355X)

```bash
docker run -itd --name gemma4-rocm \
    --ipc=host \
    --network=host \
    --privileged \
    --cap-add=CAP_SYS_ADMIN \
    --device=/dev/kfd \
    --device=/dev/dri \
    --group-add=video \
    --cap-add=SYS_PTRACE \
    --security-opt=seccomp=unconfined \
    --shm-size 16G \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    vllm/vllm-openai-rocm:gemma4 \
        --model <MODEL> \
        --host 0.0.0.0 \
        --port 8000
```

> `<MODEL>` 예시: `google/gemma-4-31B-it`, `google/gemma-4-26B-A4B-it`

주요 플래그:
- `--device=/dev/kfd`, `--device=/dev/dri` — AMD GPU 디바이스 접근
- `--group-add=video` — 비디오 그룹 권한
- `--shm-size 16G` — 공유 메모리 할당
- `-v ~/.cache/huggingface:...` — 모델 캐시 마운트

### NVIDIA Docker 배포

```bash
docker run -itd --name gemma4 \
    --ipc=host \
    --network=host \
    --shm-size 16G \
    --gpus all \
    -v ~/.cache/huggingface:/root/.cache/huggingface \
    vllm/vllm-openai:gemma4 \
        --model google/gemma-4-31B-it \
        --tensor-parallel-size 2 \
        --max-model-len 32768 \
        --gpu-memory-utilization 0.90 \
        --host 0.0.0.0 \
        --port 8000
```

---

## 텍스트 생성

### cURL

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "google/gemma-4-31B-it",
    "messages": [
      {"role": "user", "content": "Explain quantum entanglement in simple terms."}
    ],
    "max_tokens": 512,
    "temperature": 0.7
  }'
```

### Python — OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")

response = client.chat.completions.create(
    model="google/gemma-4-31B-it",
    messages=[{"role": "user", "content": "Write a poem about the ocean."}],
    max_tokens=512,
    temperature=0.7,
)
print(response.choices[0].message.content)
```

### Python — 오프라인 추론

```python
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer

model_path = "google/gemma-4-31B-it"
tokenizer = AutoTokenizer.from_pretrained(model_path)
llm = LLM(
    model=model_path,
    tensor_parallel_size=2,
    max_model_len=8192,
    gpu_memory_utilization=0.90,
    trust_remote_code=True,
)

messages = [{"role": "user", "content": "What are the three laws of thermodynamics?"}]
prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
outputs = llm.generate(prompt, SamplingParams(temperature=0.0, max_tokens=1024))
print(outputs[0].outputs[0].text)
```

---

## 멀티모달

### 이미지 이해

```python
response = client.chat.completions.create(
    model="google/gemma-4-31B-it",
    messages=[{
        "role": "user",
        "content": [
            {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}},
            {"type": "text", "text": "Describe this image in detail."},
        ],
    }],
    max_tokens=1024,
)
```

### 동적 비전 해상도

지원 값: 70 / 140 / 280(기본) / 560 / 1120 토큰/이미지

```bash
# 서버 시작 시 기본값 설정
vllm serve google/gemma-4-31B-it \
  --mm-processor-kwargs '{"max_soft_tokens": 560}'
```

### 오디오 이해

```bash
uv pip install "vllm[audio]"

vllm serve google/gemma-4-E2B-it \
  --max-model-len 8192 \
  --limit-mm-per-prompt image=4,audio=1
```

```python
response = client.chat.completions.create(
    model="google/gemma-4-E2B-it",
    messages=[{
        "role": "user",
        "content": [
            {"type": "audio_url", "audio_url": {"url": "https://example.com/audio.ogg"}},
            {"type": "text", "text": "Provide a verbatim transcription of the audio."},
        ],
    }],
    max_tokens=512,
)
```

### 비디오 이해

```bash
vllm serve google/gemma-4-E2B-it \
  --max-model-len 8192 \
  --limit-mm-per-prompt image=4,video=1
```

```python
response = client.chat.completions.create(
    model="google/gemma-4-E2B-it",
    messages=[{
        "role": "user",
        "content": [
            {"type": "video_url", "video_url": {"url": "https://example.com/video.mp4"}},
            {"type": "text", "text": "Summarize what happens in this video."},
        ],
    }],
    max_tokens=1024,
)
```

---

## 사고 모드 (Thinking Mode)

```bash
vllm serve google/gemma-4-31B-it \
  --max-model-len 16384 \
  --enable-auto-tool-choice \
  --reasoning-parser gemma4 \
  --tool-call-parser gemma4 \
  --chat-template examples/tool_chat_template_gemma4.jinja
```

```python
response = client.chat.completions.create(
    model="google/gemma-4-31B-it",
    messages=[{"role": "user", "content": "A snail climbs 3 ft/day, slides 2 ft/night. 20 ft well. How many days?"}],
    max_tokens=4096,
    extra_body={"chat_template_kwargs": {"enable_thinking": True}},
)

message = response.choices[0].message
if hasattr(message, "reasoning") and message.reasoning:
    print("=== Thinking ===\n", message.reasoning)
print("=== Answer ===\n", message.content)
```

---

## 함수 호출 (Tool Calling)

```bash
vllm serve google/gemma-4-31B-it \
  --max-model-len 8192 \
  --enable-auto-tool-choice \
  --tool-call-parser gemma4 \
  --reasoning-parser gemma4 \
  --chat-template examples/tool_chat_template_gemma4.jinja
```

```python
import json
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")

tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a location",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {"type": "string", "description": "City name"},
                "unit": {"type": "string", "enum": ["celsius", "fahrenheit"]},
            },
            "required": ["location"],
        },
    },
}]

# Step 1: 사용자 메시지 전송
response = client.chat.completions.create(
    model="google/gemma-4-31B-it",
    messages=[{"role": "user", "content": "What is the weather in Tokyo today?"}],
    tools=tools,
    max_tokens=1024,
)

message = response.choices[0].message
if message.tool_calls:
    tool_call = message.tool_calls[0]

    # Step 2: 도구 결과 반환 후 최종 답변
    response = client.chat.completions.create(
        model="google/gemma-4-31B-it",
        messages=[
            {"role": "user", "content": "What is the weather in Tokyo today?"},
            message,
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps({"temperature": 22, "condition": "Partly cloudy", "unit": "celsius"}),
            },
        ],
        tools=tools,
        max_tokens=1024,
    )
    print(response.choices[0].message.content)
```

---

## 성능 튜닝

### 처리량 vs 지연시간

| 목표 | tensor-parallel-size | batch size | 비고 |
|------|----------------------|------------|------|
| 최대 처리량 | 1–2 | 256–512 | GPU당 최고 토큰/초 |
| 최소 지연시간 | 4–8 | 8–16 | 요청당 최저 TTFT/TPOT |
| 균형 | 2 | 128 | 혼합 워크로드 |

### 메모리 최적화 플래그

```bash
--max-model-len 8192          # 컨텍스트 길이 감소
--kv-cache-dtype fp8          # FP8 KV 캐시 (~50% 절감)
--gpu-memory-utilization 0.95 # KV 캐시 용량 극대화
--limit-mm-per-prompt image=2,audio=1
```

### 전체 기능 서버 예시

```bash
vllm serve google/gemma-4-31B-it \
  --tensor-parallel-size 2 \
  --max-model-len 16384 \
  --gpu-memory-utilization 0.90 \
  --enable-auto-tool-choice \
  --reasoning-parser gemma4 \
  --tool-call-parser gemma4 \
  --chat-template examples/tool_chat_template_gemma4.jinja \
  --limit-mm-per-prompt image=4,audio=1 \
  --async-scheduling \
  --host 0.0.0.0 \
  --port 8000
```

## 관련 페이지

- [[vllm]]
- [[amd-gpu]]
- [[docker-deployment]]

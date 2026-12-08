# Local Streaming Chatbot

A command-line chatbot that runs a language model entirely on your own laptop. It needs no API key and no internet once the model is downloaded, and it costs nothing. Replies stream token by token, the bot remembers the conversation, and a built-in speed meter shows how fast the model reads and writes.

Project 33 of my 100 projects challenge.

```
you> Write a two sentence WhatsApp ad for my mitumba stall.
bot> Get ready to save big on quality mitumba clothes at our stall in Gikomba! ...
[first token 0.60s | prefill 98 tok @ 169 tok/s | decode 48 tok @ 16.0 tok/s]
```

## Features

- **Local model.** Llama 3.2 1B runs through [Ollama](https://ollama.com) on a CPU-only laptop with 8 GB of RAM.
- **Streaming.** Text appears as it is generated instead of after the full reply.
- **Conversation memory.** The full message history is resent on each turn, because model APIs are stateless.
- **Commands.** `/reset` clears memory but keeps the system prompt. `/exit` quits.
- **Error handling.**
  - A missing model or a stopped Ollama server gives a clear message instead of a crash.
  - Ctrl+C stops a reply mid-stream without corrupting the history.
- **Speed meter.** Each reply reports three numbers:
  - Time to first token.
  - Prefill speed, meaning how fast the prompt is read.
  - Decode speed, meaning how fast the reply is written.

## What the speed meter shows

The figures come from three turns of one conversation on a CPU-only laptop. They are a single run, not a benchmark.

| Turn | Prompt tokens (prefill) | Prefill speed | Decode speed |
|---|---|---|---|
| 1 | 45 | 98 tok/s | 16.4 tok/s |
| 2 | 98 | 169 tok/s | 16.0 tok/s |
| 3 | 160 | 356 tok/s | 21.1 tok/s |

- **The prompt grows every turn.** Full-history memory has a real cost, and in a long chat it will eventually exceed the context window.
- **Decode runs at about 16 to 21 tok/s.** Reading the model's weights from memory is the bottleneck, so writing never gets much faster. The 21.1 figure on turn 3 came from a 7-token reply, so it is the least reliable of the three.
- **Prefill got faster per token as the prompt grew.** Larger batches use the processor more efficiently. In short chats, the speed users feel comes mostly from decode.

## Run it

1. Install Ollama from https://ollama.com/download.
2. Download the model:

   ```powershell
   ollama pull llama3.2:1b
   ```

3. Set up Python and start the chat:

   ```powershell
   python -m venv .venv
   .venv\Scripts\pip install ollama
   .venv\Scripts\python chat.py
   ```

To try another model, change `MODEL` at the top of `chat.py`, for example to `llama3.2:3b` if you have the RAM.

## How it works

1. `messages` holds the system prompt and every turn. It is the bot's only memory.
2. `ollama.chat(..., stream=True)` returns a generator. Each chunk is printed with `flush=True` the moment it arrives.
3. The final chunk carries Ollama's own token counts and timings in nanoseconds, which the speed meter turns into tokens per second.
4. If a request fails, the user message is removed again so the history stays consistent.

## Next steps

- Use a sliding window or summary memory so long chats stay fast.
- Save and load conversations to a JSON file.
- Add a temperature setting with `options={"temperature": ...}`.

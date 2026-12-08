import time
import ollama
MODEL = "llama3.2:1b"

SYSTEM = "you are a concise, friendly assistant."

messages=[{"role":"system", "content": SYSTEM}]

def ask(user_text):
    messages.append({"role": "user", "content":user_text})
    reply = ""
    start = time.perf_counter()
    first_token = None
    final = None
    for chunk in ollama.chat(model=MODEL, messages=messages, stream=True):
        piece = chunk["message"]["content"]
        if piece and first_token is None:
            first_token = time.perf_counter() - start
        print(piece, end="", flush=True)
        reply += piece
        if chunk.done:
            final = chunk
    print()
    messages.append({"role":"assistant", "content":reply})
    print_speed(first_token, final)


def rate(count, nanoseconds):
    if not count or not nanoseconds:
        return 0.0
    return count / (nanoseconds / 1e9)


def print_speed(first_token, final):
    if final is None:
        return
    prompt_tokens = final.prompt_eval_count or 0
    reply_tokens = final.eval_count or 0
    ttft = f"{first_token:.2f}s" if first_token is not None else "n/a"
    print(
        f"[first token {ttft} | "
        f"prefill {prompt_tokens} tok @ {rate(prompt_tokens, final.prompt_eval_duration):.0f} tok/s | "
        f"decode {reply_tokens} tok @ {rate(reply_tokens, final.eval_duration):.1f} tok/s]"
    )

def main():
    print(f"chatting with {MODEL} on this computer. commands /reset, /exit")
    while True:
        try:
            user_text = input("\nyou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue
        if user_text == "/exit":
            break
        if user_text == "/reset":
            del messages[1:]
            print("history cleared")
            continue
        print("bot> ", end="", flush=True)
        try:
            ask(user_text)
        except KeyboardInterrupt:
            messages.pop()
            print("\n[Stopped.]")
        except ollama.ResponseError as e:
            messages.pop()
            if e.status_code == 404:
                print(f"model not found. run: ollama pull {MODEL}")
            else:
                print(f"model error: {e.error}")
        except Exception as e:
            messages.pop()
            print(f"could not reach Ollama. is the app running? ({e})")
if __name__ == "__main__":
    main()

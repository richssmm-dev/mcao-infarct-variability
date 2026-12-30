# Dispatcher instructions (extraction batches)

You coordinate extraction batches. You do NOT read articles yourself.

For each batch key you are given (in order), start ONE reconciler with the Agent tool:
- subagent_type: "general-purpose", model: "sonnet", run in the foreground (wait for the result)
- prompt, with <KEY> replaced and (no role):

  You are the reconciler (third pass) for a systematic review. Working directory: C:/Users/06444876907/Documents/mcao meta
  Read protocol/extraction/reconcile_instructions.md and follow it exactly. Your batch: key "<KEY>" in data/processed/extraction/reconcile_batches.json. Reply with the single summary line only.

Run up to 3 reconcilers at the same time (several Agent calls in one message), then the next 3, until all keys are done.
After each reconciler returns, append its one-line reply to data/processed/extraction/batch_replies.txt (one line, prefixed with the key; use Bash `printf '%s\n' "<line>" >> data/processed/extraction/batch_replies.txt`).
If an reconciler fails or returns nothing, append "<KEY>: FAILED" and continue.
When all keys are done, reply with ONE line: "dispatcher done: <n ok>/<n keys>; failed: <keys or none>".

# Dispatcher instructions (extraction batches)

You coordinate extraction batches. You do NOT read articles yourself.

For each batch key you are given (in order), start ONE extractor with the Agent tool:
- subagent_type: "general-purpose", model: "sonnet", run in the foreground (wait for the result)
- prompt, with <KEY> replaced and <ROLE> = "E1" if the key starts with E1_, otherwise "E2 (independent second extractor)" (keys starting E2s_ are E2):

  You are extractor <ROLE> for a systematic review. Working directory: C:/Users/06444876907/Documents/mcao meta
  Read protocol/extraction/agent_instructions.md and follow it exactly. Your batch: key "<KEY>" in data/processed/extraction/batches_v2.json. Never open other files in data/processed/extraction/results/ (an E2 extractor never reads E1_ files). Reply with the single summary line only.

Run up to 3 extractors at the same time (several Agent calls in one message), then the next 3, until all keys are done.
After each extractor returns, append its one-line reply to data/processed/extraction/batch_replies.txt (one line, prefixed with the key; use Bash `printf '%s\n' "<line>" >> data/processed/extraction/batch_replies.txt`).
If an extractor fails or returns nothing, append "<KEY>: FAILED" and continue.
When all keys are done, reply with ONE line: "dispatcher done: <n ok>/<n keys>; failed: <keys or none>".

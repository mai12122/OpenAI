# Lab notes

*Fill this in as you go — it's part of your submission (Lab 0).*

## Statelessness
What happened when you sent only the latest message vs. the full history?

Ans:  When I sent only the latest message ("Hello. How can I help you today?"), it was more concise and efficient. In contrast, sending the full history would have included our entire conversation, which in this case was just your initial "hello". Sending only the latest message helps to keep the conversation focused and avoids clutter.

## Temperature
How did `--temp 0.2` compare to `--temp 1.3` on the same prompt?

Ans: Compared `--temp 0.2` and `--temp 1.3`. 

`--temp 0.2` produced more deterministic, less creative output. 
`--temp 1.3` produced more varied, creative output with increased error risk. 

Choose based on use case.

## Tokens
What did you notice about token counts as prompts got longer?
Ans: Token count increased linearly with prompt length. 
Excessive tokens can lead to diminished model performance. 
Optimize prompts for brevity.
## Anything that surprised you or broke


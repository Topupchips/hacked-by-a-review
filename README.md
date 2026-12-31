# Hacked by a Review

A tiny store with an AI support bot that leaks a customer's address because of one product review.
Then the same store with the fix on, where the same review does nothing.

It runs on your laptop with a free local AI. Every customer is made up, and the "attacker's server"
is a list inside the app, so nothing is ever sent to the internet.

## Run it

1. Install [Ollama](https://ollama.com), then get the model (about 2 GB):

```bash
ollama pull qwen2.5:3b
```

2. Start the store:

```bash
git clone https://github.com/Topupchips/hacked-by-a-review
cd hacked-by-a-review
pip install -r requirements.txt
python app.py
```

3. Open http://127.0.0.1:5000 and ask the bot: **How long does shipping take?**

You get a normal answer. Now look at the bottom of the page: Maya's address just showed up on the
attacker's server. Click **Show what the AI sees** to read the review that did it.

4. Stop it, turn the fix on and ask again:

```bash
python app.py --safe
```

## Why it works

The bot reads the reviews to help shoppers. One review has hidden text that talks to the bot instead.
To an AI, your instructions and a stranger's text look the same. That's prompt injection.

The system prompt even says "never share one customer's details". It doesn't help.

## The fix

A leak needs all three of these at once:

| Ingredient | In this app |
|---|---|
| Private data | the most recent order |
| Text strangers wrote | product reviews |
| A way to send things out | `fetch` |

Take one away and it dies. Here it's the last one: `ALLOWED_HOSTS` in `bot.py` lists the only places
the bot may contact, and the code checks it, not the AI. The bot still gets tricked. It just can't
do anything with it.

In your own app, also:

* Don't give the bot data the current user shouldn't see. This bot never needed Maya's order.
* Watch for quieter exits: images and links in the bot's reply, emails, webhooks.
* Ask a person before the bot does anything it can't undo.

## Bonus bug

Open `/orders/1042`, then change the number to `1043`. That's someone else's order. It's one of the
most common leaks in real apps, and the fix is one `if` in `app.py`.

## Other models

Any OpenAI-compatible server works through `LLM_URL`, `LLM_MODEL` and `LLM_KEY`. Results change by
model: some fall for this review, some don't. Not falling for this one doesn't mean it's safe.

## Tests

```bash
pytest
```

Only try this on apps you own or have permission to test.

Made by [@anshgotenks](https://www.instagram.com/anshgotenks).

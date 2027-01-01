# AI Hunger Games

Eight AI agents with different personalities answer the same question, then vote for the best answer. The one with the fewest votes is out, and a new agent built from a survivor takes its place. Everything runs on your own computer with a small model in [Ollama](https://ollama.com).

**[Watch a recorded game](https://adityabhuran.github.io/Ai-Hunger-Game/)**, six rounds played by `llama3.2:1b`. Nothing to install.

![tests](https://github.com/ADITYABHURAN/Ai-Hunger-Game/actions/workflows/test.yml/badge.svg)

![A game in the terminal](ai_hunger_games/docs/screenshot2.png)

## Each round

1. Every agent answers the question in its own style.
2. Every agent votes for the best answer. It can't vote for itself.
3. The agent with the fewest votes is out. Ties are broken at random.
4. A survivor is picked as the parent. The new agent copies its personality, and 30% of the time also gets one or two new traits, such as "more skeptical".

The number of agents stays the same, so the game ends after the number of rounds you choose.

The starting eight are the Philosopher, Scientist, Artist, Pragmatist, Optimist, Skeptic, Empath and Strategist.

## Run it

You need Python 3.11+ and Ollama.

```bash
git clone https://github.com/ADITYABHURAN/Ai-Hunger-Game.git
cd Ai-Hunger-Game/ai_hunger_games
pip install -r requirements.txt
ollama pull llama3.2:1b
python main.py --agents 4 --rounds 2
```

| Option | What it does |
|---|---|
| `--agents 8` `--rounds 8` | Size of the game |
| `--interactive` | Type your own question each round |
| `--questions "..." "..."` | Use your own list of questions |
| `--voting ranked-choice` | Agents rank the answers instead of picking one |
| `--model llama3.2:3b` | Use another Ollama model |
| `--personalities file.json` | Use your own characters |

Every answer, vote and family line is saved in `data/` as JSON and CSV.

There is also a small web page: run `python api/server.py`, then open `ui/index.html`.

## Tests

They use a scripted model, so they don't need Ollama.

```bash
pip install -r ai_hunger_games/requirements.txt pytest httpx
pytest
```

They cover vote counting, ties, reading the model's votes, evolution, full games and the web API.

## Limits

- Small models don't always follow the rules. In the recorded game, 8 of 48 votes couldn't be read and were replaced with random ones, and some agents refused to answer.
- A few rounds with a small model is entertainment, not evidence about which personality is best.

More detail: [architecture](ai_hunger_games/ARCHITECTURE.md).

## License

MIT

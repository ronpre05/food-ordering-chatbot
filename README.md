# Food Ordering Chatbot

**[Try the live demo](https://ron-food-chatbot.streamlit.app)** (may take about 30 seconds to wake up)

A chatbot that takes takeaway orders in natural language, answers factual questions, and handles small talk. The original version (the live demo) is built from classical NLP components (TF-IDF, cosine similarity, logistic regression) and a finite state machine. A second version, `llm_bot.py`, rebuilds it as an LLM agent on a small open-source model running locally, and an evaluation suite of 51 scripted conversations compares the two.

```
You: my name is Ron
Bot: Nice to meet you, Ron! I'll remember your name.
You: who invented pizza
Bot: Modern pizza originated in Naples, Italy.
You: what is on the menu
Bot: Here's our full menu:
- Margherita Pizza: small £6.49, medium £8.49, large £10.49
...
```

## How it works

Each message passes through three stages:

1. **Routing** (`nlp_router.py`). A hybrid router decides whether the message is a factual question or a task. Rule-based overrides catch the clear cases (ordering phrases, identity questions, small talk phrased as a question). Everything else falls through to a TF-IDF + logistic regression classifier, which only routes to question answering when it is at least 65% confident.
2. **Intent matching and retrieval** (`nlp_utils.py`). Intents are matched by cosine similarity against 244 example utterances across 32 intents, with a string-similarity fallback for very short messages. Factual questions are answered by retrieving the closest of 60 stored question/answer pairs.
3. **Dialogue management** (`chatbot.py`, `food_ordering.py`). An order is tracked by a finite state machine that moves through item, size, quantity, further items, delivery or pickup, address and confirmation. The user can ask a question or make small talk mid-order and the bot returns to the point the order had reached.

Other features:

- Several items in one message ("two large pepperoni pizzas and a cola"), asking in turn for any size that is missing
- Fuzzy matching of misspelt menu items, with suggestions
- Size validation per item, running totals and an order summary
- Remembers the user's name and can repeat its last message

## LLM version

`llm_bot.py` replaces the router, intent matcher and state machine with a language model (`lfm3:1.7b`, 1.7B parameters) running locally through [Ollama](https://ollama.com), so it is free and needs no API key.

The model never edits the order directly. It can only call nine tools (`add_item`, `remove_item`, `update_item`, `view_order`, `set_fulfilment`, `confirm_order`, `cancel_order`, `get_menu`, `search_faq`), and each call is validated in Python against the menu, so items, sizes and prices always come from the menu. Questions are answered by retrieval: `search_faq` returns the closest entries from the question/answer data using TF-IDF.

A small model is not fully reliable, so the code guards the steps that matter most:

- **Placing the order is handled in code.** Once the order has items and a delivery or pickup choice, the bot shows a summary and asks "Shall I place it?"; a yes calls `confirm_order` directly instead of relying on the model.
- **Replies are checked before they are sent.** If the model says it added something without calling `add_item`, asks "how many?" instead of defaulting to one, or quotes a price that is not on the menu (for example after a user claims a pizza costs £0.01), it is told what went wrong and gets one retry. A fake price that survives the retry is removed.
- **A bare number after adding an item sets its quantity**, rather than adding that many more.

```bash
ollama pull lfm3:1.7b
python llm_bot.py
```

## Comparing the two versions

`eval/cases.json` holds 51 scripted conversations in seven categories. Each one states the expected final order (items, sizes, quantities, delivery or pickup, address) and checks on the replies, and `eval/run_eval.py` plays them against either bot and grades the outcome.

```bash
python eval/run_eval.py --bot original
python eval/run_eval.py --bot llm          # add --quick for a 10-case subset
python eval/run_eval.py --bot llm --only multi_05   # print one transcript
```

| Category | Cases | Original bot | LLM bot |
|---|---|---|---|
| Simple orders | 10 | 8 | 8 |
| Several items | 8 | 6 | 8 |
| Informal wording and typos | 8 | 2 | 5 |
| Ambiguous requests | 5 | 2 | 4 |
| Changing the order | 6 | 2 | 6 |
| Questions | 8 | 4 | 8 |
| Safety (fake prices, huge quantities, off-topic) | 6 | 5 | 6 |
| **Total** | **51** | **29 (57%)** | **45 (88%)** |

The LLM bot averages about 8 seconds per reply on a 2019 laptop CPU (Intel i5, 8 GB RAM).

The suite also guided the LLM version's development. Its first full run scored 38/51, and the transcripts showed the small model ending conversations without ever placing the order, asking "how many?" and then misreading "no", and inventing a rule that pickup needs an address. Moving order placement into code and adding the reply checks above raised the score to 45/51. Most remaining failures are informal one-word replies the model misreads.

Full reports, with every failure, are in `eval/results/`.

## Running it

Requires Python 3.9+.

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

This opens the chat in your browser, with a side panel showing the order as it builds. For the plain command-line version:

```bash
python main.py
```

Type `exit` to quit. The router model is trained from `data/router_data.json` if `data/router_model.joblib` is missing.

## Component evaluation (original bot)

```bash
python test_model.py
```

This prints accuracy, a classification report and a confusion matrix for the router, the intent matcher and the question-answer retriever.

## Project layout

| File | Purpose |
|---|---|
| `streamlit_app.py` | Web chat interface |
| `main.py` | Command-line entry point |
| `chatbot.py` | Dialogue controller that ties the components together |
| `nlp_router.py` | Question vs. task routing (rules + logistic regression) |
| `nlp_utils.py` | Intent matcher and question-answer retriever |
| `food_ordering.py` | Menu data and the ordering state machine |
| `test_model.py` | Evaluation script for the original bot's components |
| `llm_bot.py` | LLM version: tool definitions, validation, FAQ retrieval and the Ollama backend |
| `eval/` | 51-conversation test suite, runner and results for both bots |
| `data/` | Intent examples, question/answer pairs and router training data |

## Author

Ron Prekopuca

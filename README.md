# Telugu food safety guide

A Telugu-first guide for street-food vendors and small farmers in Andhra Pradesh and Telangana. Ask in Telugu or English about FSSAI hygiene, registration, water, ice, cooking oil, temperatures, handwashing, pests, and post-harvest handling. Every answer names the source section. The app runs with no API key.

**Author:** Dr. Y. Dileepsean, PhD, Processing and Food Engineering. This is the food-safety chatbot for street vendors listed on his resume, extended with post-harvest notes for small farmers.

## Problem

A vendor on a cart, and a farmer drying paddy or groundnut, need the same kind of answer: short, in Telugu, and tied to a real rule or a named extension guide. Posters and portals are long, English-first, and easy to misquote. This app keeps a small curated knowledge base and retrieves the note that matches the question, instead of inventing a regulation number.

## Demo

Telugu answer on frying oil, with the Schedule 4 source under the text:

![Telugu answer on the oil limit, with the source section and the safety note](docs/screenshots/telugu-oil-answer.png)

English answer on registration, after the language toggle:

![English answer on how to apply for FSSAI registration](docs/screenshots/english-registration-answer.png)

The home screen in Telugu, including the disclaimer and the stall checklist:

![Telugu home screen with example questions and the safety disclaimer](docs/screenshots/telugu-home.png)

A question outside the notes is refused. The app does not invent a rule:

![Off-topic question refused, with the FSSAI helpline](docs/screenshots/off-topic-refusal.png)

Short walk-through of a Telugu question, the English toggle, and that refusal:

![Asking in Telugu, then switching the interface to English](docs/screenshots/demo.gif)

## Architecture

```mermaid
flowchart LR
  user[Vendor or farmer]
  ui[Streamlit UI\nTelugu or English]
  detect[Script detection]
  retriever[Local retriever\nTF-IDF character n-grams plus BM25]
  notes[(knowledge/\nTelugu and English notes)]
  extract[Extractive answer\nplus source section]
  llm{Fluent mode\nand an API key?}
  model[Gemini or OpenAI-compatible]
  out[Answer, citation, disclaimer]

  user --> ui --> detect --> retriever
  notes --> retriever
  retriever --> extract
  retriever --> llm
  llm -->|no key, or local mode| extract
  llm -->|optional key| model
  extract --> out
  model --> out
```

The default path never calls a model. Notes are markdown sections with an id, a source line, and an official URL. The retriever searches only the language of the question. Character n-grams carry Telugu, because a word-splitter cuts vowel signs off the consonants. BM25 is a second score on whole words. If the best score is weak, the app says it does not know and points to the FSSAI helpline. It does not guess a number.

Fluent mode is optional. A Gemini key or an OpenAI-compatible key in Streamlit secrets rewrites the retrieved notes into smoother sentences. The source cards still come from the notes, not from the model's memory. If the call fails, the local answer is shown.

## How to run

Python 3.11 or newer.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the URL Streamlit prints. The default language is Telugu. Type a question or use an example. The interface language changes labels. The answer language follows the question.

Check retrieval on the fixed set of 20 questions:

```bash
python -m eval.run_eval
pytest
```

`eval/run_eval.py` prints top-1 and top-3 hit rate and exits with status 1 if top-3 is below 90 percent. On this knowledge base the current result is 20/20 top-1 and 20/20 top-3.

## How to deploy

No key is required for the local retriever. The free hosts below are enough.

### Streamlit Community Cloud

1. Merge this project to the GitHub repository you will connect.
2. Sign in at [share.streamlit.io](https://share.streamlit.io) with that GitHub account.
3. Create an app. Choose the repository, the branch, and main file `app.py`.
4. Deploy. The first start installs `requirements.txt`. There is no model download.
5. Optional fluent answers: in the app's Advanced settings, open Secrets and paste:

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-2.5-flash"
```

Or use an OpenAI-compatible endpoint:

```toml
OPENAI_API_KEY = "your-key"
OPENAI_MODEL = "gpt-4o-mini"
OPENAI_BASE_URL = "https://api.openai.com/v1"
```

A copy of those names is in `.streamlit/secrets.toml.example`. Do not commit a filled `secrets.toml`.

### Hugging Face Spaces

1. Create a Space with the Streamlit SDK and point it at this repository, or upload these files. The entry file is `app.py`.
2. Secrets, if you want fluent mode, go in Space settings under Variables and secrets, with the same names as above.
3. If you prefer the Docker SDK, the included `Dockerfile` listens on port 7860.

## What the notes cover

| Topic | Where the number or rule comes from |
| --- | --- |
| Stall place, cart height, waste, utensils | Schedule 4, Part I, petty food businesses and street vendors |
| Who needs registration, and the old Rs 12 lakh figure | FSSAI order of 13 March 2026, effective 1 April 2026, which replaced earlier turnover bands. Registration is up to Rs 1.5 crore in that order. |
| FoSCoS steps, Form A, fees, certificate | Regulation 2.1.1 and 2.1.7, plus the FoSCoS eligibility list updated 1 April 2026 |
| Water and ice | Schedule 4, Part I for stalls; Part II section 4.4 and Part V for ice in drinks |
| Frying oil | Schedule 4, Part V, and the 2017 amendment: Total Polar Compounds above 25 percent, oil shall not be used. Guidance Note 06/2018 for handling. The note says it is not itself the law. |
| Fridge, hot holding, cooling, reheating | Part I gives the street-vendor fridge as 4°C to 6°C. Part V gives the catering figures, including hot holding at 60°C and reheating to 74°C. |
| Flies and hands | Schedule 4, Part I. The 20-second scrub is a training practice, not a Schedule 4 number. |
| Paddy, groundnut, mango, tomato, chilli | ICAR and ICRISAT extension guidance, and Dr YSR Horticultural University mango notes. These are not FSSAI legal limits. |
| Pesticide doses | Not in this guide. The answer tells the person to read the label and ask the local KVK. |

Official pages are linked from the answer. The compendium used for Schedule 4 is the FSSAI licensing regulations PDF. FoSCoS is [foscos.fssai.gov.in](https://foscos.fssai.gov.in/). The national helpline quoted in FSSAI's own FAQ is 1800-11-2100.

## Limitations

- Local mode quotes the closest sentences. It does not write a new paragraph, and it can miss a figure if that figure's sentence does not share words with the question. The tests lock the figures vendors ask for most often.
- The notes are a curated reading of public FSSAI texts and extension guides, not the full gazette and not legal advice.
- Turnover rules changed in 2026. The notes say so, and they tell the vendor to follow the FoSCoS screen on the day they apply. A later order can move the numbers again.
- Part V temperature and oil rules are written for catering and food-service establishments. The app labels them that way and still offers them as the practical figures for the same foods on a cart.
- Telugu and English are separate indexes. A question that mixes both scripts heavily is answered in whichever script is stronger.
- There is no pesticide dose, no medical advice, and no judgement on a batch of food that already smells spoiled.
- Fluent mode can still phrase a note badly. Read the source card. Do not put a real key in the repository.

## Roadmap

- A spoken question, for vendors who would rather talk than type.
- A WhatsApp front end on the same notes.
- More crops reviewed with a Krishi Vigyan Kendra in Andhra Pradesh or Telangana.
- A small multilingual embedding model as a second ranker, still with the same refusal when the notes do not match.
- Review of the note text by a Food Safety Officer.

## Tests

`tests/` checks that both languages carry the same note ids, that every link is https on an official host, that the Rs 12 lakh figure is not left as the current threshold, that answers cite a source, that an off-topic question is refused, and that the 20-question eval clears the hit-rate bar.

## License

[MIT](LICENSE). Copyright 2026 Dr. Y. Dileepsean.

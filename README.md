# Harvesting AI

A farmer says what they see in the field, in Hindi or English, and hears what to do now and what to change next season.

![Paper wheat in front of a pink paper sun](frontend/og.jpg)

## How it helps

- **Type it or say it.** The question can be spoken in Hindi or English, and the answer can be read aloud line by line. That matters for people who don't read easily.
- **A field guide that's always there.** Twenty pages cover rust, blast, armyworm, whitefly, blight, water, soil, storage and safe spraying. Each one is in both languages.
- **It works without the internet.** After the first visit, the site and the guide open with no signal.
- **An AI helper on top.** When the server is running, it writes a page for the exact question and adds it below the guide's.
- **It knows when to stop.** It never gives a pesticide brand or dose. It sends people to their Krishi Vigyan Kendra, or to the free Kisan Call Centre on 1800 180 1551.

## Run it

The website has no build step:

```bash
cd frontend
npx serve .
node --test       # checks the guide in both languages
```

The AI helper is optional. It needs a [Gemini API key](https://aistudio.google.com/apikey):

```bash
cd backend
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # put your key in .env and never commit it
export $(grep -v '^#' .env | xargs)
python app.py                # http://localhost:5000
python -m unittest
```

The address of the helper is in the `advice-server` tag at the top of `frontend/index.html`.

## The helper's one address

`POST /ask` with `{"query": "yellow powder on my wheat"}` replies with:

```json
{
  "answer": {
    "en": { "title": "…", "signs": "…", "now": ["…"], "next": ["…"] },
    "hi": { "title": "…", "signs": "…", "now": ["…"], "next": ["…"] }
  },
  "english": "the same page as plain text",
  "hindi": "the same page as plain text"
}
```

An answer with anything missing is thrown away, and the website carries on with the guide.

## What's where

| File | What it does |
| --- | --- |
| `frontend/guide.js` | The twenty pages, and how a question finds the right one |
| `frontend/words.js` | Every word on the screen, in both languages |
| `frontend/art.js` | The wheat field and the seed packet pictures |
| `frontend/sw.js` | Keeps the site on the device for when there's no signal |
| `backend/app.py` | The AI helper |

## Limits

The guide is general advice, and it hasn't been reviewed by an agriculture officer. Soil, seed and weather differ from village to village, so check locally before spending money. The AI can be wrong, and its pages say so.

---

Made by **Komal Lakhwan** and [Akash Lakhwan](https://akash-portfolio-ashy.vercel.app/)

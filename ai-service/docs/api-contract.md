# AI service API

Version 1.0.0, 685 foods, written from the running service on 2027-01-02.

One photo in, every food in it out: name, weight, calories, protein, carbohydrates and
fat. The .NET backend calls this service inside the private network. It has no
authentication, so never expose it to the internet.

Base URL in development: `http://127.0.0.1:8800`. Swagger UI: `/docs`. OpenAPI file:
`/openapi.json`, also saved here as [openapi.json](openapi.json).

| Method and path | Use |
|---|---|
| `POST /predict` | read a photo |
| `POST /estimate` | correct a name or answer questions for the same photo, no upload |
| `POST /chat` | the assistant: questions before the photo, values, ideas for a meal |
| `GET /foods` | all supported foods with values per 100 g, also listed in [foods.md](foods.md) |
| `GET /health` | ready check |

## POST /predict

`multipart/form-data`. Only `file` is required (JPEG, PNG or WebP).

| Field | Allowed | Meaning |
|---|---|---|
| `file` | image | the photo |
| `people` | whole number 1 to 20 | how many people share the plate |
| `size` | `very_small` `small` `normal` `large` `very_large` | one person's portion |
| `pieces` | 0 to 20, steps of 0.5 | pieces of meat, or of the food itself |
| `cups` | 0 to 10, steps of 0.5 | cups of cooked rice, pasta or bulgur |
| `oil` | `low` `normal` `high` | how much oil was used |
| `grams` | above 0, up to 5000 | weight of the food, when the user knows it |
| `eaten` | above 0, up to 4 | how much of the share was eaten: `0.5` is half, `2` is two plates |
| `foods` | labels, comma separated | what the user says is on the plate, for example `maqluba=2,green_salad`: two pieces of meat in the maqluba |

Leave a field out, or send an empty string, when the user did not answer. `size`,
`pieces`, `cups`, `oil` and `grams` apply to the first food named in `foods`, or to the
largest one. `people` and `eaten` apply to the whole photo.
`foods` makes the names more likely, it does not force them: the photo still decides.

```bash
curl -F "file=@plate.jpg" -F "people=2" http://127.0.0.1:8800/predict
```

### Reply 200

```json
{
  "token": "3b07b02e75694eec8dd4de294220e4f6",
  "foods": [
    {
      "id": 0,
      "box": [0.1633, 0.1324, 0.73, 0.8211],
      "boxes": [[0.1633, 0.1324, 0.73, 0.8211]],
      "spots": [[0.5821, 0.2789], [0.6757, 0.4493]],
      "label": "falafel",
      "name": "فلافل",
      "confident": true,
      "known": true,
      "predictions": [
        {
          "label": "falafel",
          "name": "فلافل",
          "confidence": 0.8983,
          "nutrition": {
            "kind": "exact",
            "per100": {"kcal": 333.0, "protein": 13.3, "fat": 17.8, "carbs": 31.8},
            "serving_g": 102
          }
        }
      ],
      "estimate": {
        "grams": 213.0,
        "kcal": 711,
        "protein": 28.8,
        "carbs": 68.8,
        "fat": 35.7,
        "low": 132,
        "high": 295,
        "pieces": 13.0
      },
      "inside": [
        {"part": "legumes", "name": "بقوليات", "grams": 184, "protein": 28.8},
        {"part": "oil", "name": "زيت ودهون", "grams": 30, "protein": 0.0}
      ],
      "where": [
        {
          "box": [0.0783, 0.0291, 0.815, 0.9244],
          "side": 16,
          "cells": ["", "legumes", "legumes"]
        }
      ],
      "used_answers": ["people"],
      "questions": [
        {
          "field": "pieces",
          "text": "كم حبة فلافل في الصحن؟ (نحو 17 غ لكل حبة فلافل)",
          "min": 0.0,
          "max": 20.0,
          "step": 0.5,
          "start": 13.0
        },
        {
          "field": "oil",
          "text": "كيف كان الزيت أو السمن في الأكل؟",
          "choices": [{"value": "low", "label": "قليل"}]
        }
      ]
    },
    {
      "id": 1,
      "box": [0.0, 0.0, 0.1639, 0.2932],
      "boxes": [[0.0, 0.0, 0.1639, 0.2932]],
      "spots": [],
      "label": "tahini",
      "name": "طحينة",
      "confident": true,
      "known": true,
      "predictions": [
        {
          "label": "tahini",
          "name": "طحينة",
          "confidence": 0.9944,
          "nutrition": {
            "kind": "exact",
            "per100": {"kcal": 697.0, "protein": 19.7, "fat": 62.4, "carbs": 14.2},
            "serving_g": 40
          }
        }
      ],
      "estimate": {
        "grams": 83.0,
        "kcal": 582,
        "protein": 16.4,
        "carbs": 11.8,
        "fat": 52.1,
        "low": 52,
        "high": 115,
        "pieces": null
      },
      "inside": [{"part": "nuts", "name": "مكسرات", "grams": 83, "protein": 16.4}],
      "where": [{"box": [0.0, 0.0, 0.1885, 0.3372], "side": 16, "cells": ["", "nuts", "nuts"]}],
      "used_answers": ["people"],
      "questions": [
        {
          "field": "size",
          "text": "ما حجم حصة الشخص الواحد؟ (العادية نحو 40 غ)",
          "choices": [{"value": "very_small", "label": "صغيرة جداً"}]
        }
      ]
    },
    {
      "id": 2,
      "box": [0.7478, 0.383, 1.0, 0.782],
      "boxes": [[0.7478, 0.383, 1.0, 0.782], [0.4726, 0.0, 0.657, 0.1384]],
      "spots": [[0.8466, 0.6549], [0.5655, 0.0685]],
      "label": "pita_bread",
      "name": "خبز عربي",
      "confident": false,
      "known": true,
      "predictions": [
        {
          "label": "pita_bread",
          "name": "خبز عربي",
          "confidence": 0.8609,
          "nutrition": {
            "kind": "exact",
            "per100": {"kcal": 275.0, "protein": 9.1, "fat": 1.2, "carbs": 55.7},
            "serving_g": 90
          }
        }
      ],
      "estimate": {
        "grams": 151.0,
        "kcal": 409,
        "protein": 13.8,
        "carbs": 84.3,
        "fat": 1.8,
        "low": 94,
        "high": 209,
        "pieces": 1.5
      },
      "inside": [{"part": "bread", "name": "خبز وعجين", "grams": 151, "protein": 13.8}],
      "where": [
        {
          "box": [0.7099, 0.3231, 1.0, 0.8419],
          "side": 16,
          "cells": ["", "bread", "bread"]
        },
        {
          "box": [0.445, 0.0, 0.6847, 0.1592],
          "side": 16,
          "cells": ["", "bread", "bread"]
        }
      ],
      "used_answers": ["people"],
      "questions": [
        {
          "field": "pieces",
          "text": "كم رغيف في الصحن؟ (نحو 90 غ لكل رغيف)",
          "min": 0.0,
          "max": 20.0,
          "step": 0.5,
          "start": 1.5
        }
      ]
    }
  ],
  "people": 2,
  "eaten": null,
  "family": false,
  "total": {
    "grams": 447.0,
    "kcal": 1702,
    "protein": 59.0,
    "carbs": 164.9,
    "fat": 89.6,
    "low": 342,
    "high": 552,
    "per_person": {"grams": 223.5, "kcal": 851, "protein": 29.5, "carbs": 82.5, "fat": 44.8}
  },
  "questions": [
    {
      "field": "people",
      "text": "لكم شخص هذا الصحن؟",
      "min": 1.0,
      "max": 20.0,
      "step": 1.0
    }
  ]
}
```

- `foods` is sorted by weight, the largest first. It is empty and `total` is `null` when
  there is no food in the photo, for example when it shows a person. Show a short message
  then, without suggestions.
- `box` is left, top, right, bottom as shares of the photo (0 to 1). `boxes` holds every
  place of that food: three balls of falafel that lie apart are one food with three boxes.
  `spots` is the middle of every piece that was counted.
- `inside` lists what the food is made of, with the weight of each part and the protein that
  comes from it. It follows the known recipe and is changed by what is seen in the photo and
  by the answers of the user, so a maqluba without chicken has no `chicken` here.
- `where` is a map to colour the ingredients on the photo: `side` rows of `side` cells over
  the area `box`, each with the name of a part of `inside` or an empty text. It is optional.
  The sample shows a few of its 256 cells.
- `confidence` is a number from 0 to 1. Each food has three `predictions`, best first. The
  sample above is shortened to one, and to one choice in the question about oil.
- `confident: false` means the name is a guess: show the suggestions and let the user pick
  or type one. The weight and the values are still usable.
- `known: false` means the food is not one of the supported ones, so its values are added up
  from the ingredients that are seen.
- `kcal` is always 4 x protein + 4 x carbs + 9 x fat.
- `low` and `high` are the likely range of the weight.
- `questions` are ready to show, in Arabic. All of them are optional, and they stay in the
  reply after they are answered.
- `people` and `eaten` count for every food in the photo, the other answers for one food.
- `total.per_person` is what one person ate: the total divided by `people`, times `eaten`.
  This is the value to store in the diary of the user.
- `family: true` means the plate looks like a tray for more than one person and nobody said
  for how many yet. Ask that question first: without it the totals are for the whole tray.
- `start` in a question is what the service thinks itself: how many people the tray feeds, or
  how many pieces it counted. Show it as a guess that the user can accept or move.
- `estimate.pieces` is the number of pieces the service counted, for foods that are eaten by
  the piece (falafel, kibbeh, eggs). It is `null` for the others.

## POST /estimate

JSON. Uses the photo behind `token` again, so it answers in a few milliseconds. The reply
has the same shape as `/predict`.

```json
{"token": "3b07...", "food": 0, "label": "mansaf", "pieces": "2", "people": "4"}
```

- `food` is the `id` of the food, 0 when left out.
- `label` renames that food. It can be a label from `predictions` or `/foods`, or an Arabic
  name. `not_food` removes the food from the reply.
- The answers sent replace all earlier answers of that food, and `people` and `eaten`
  replace the earlier ones. Send the full set every time, as strings.
- The service keeps the last 200 photos in memory. After that, or after a restart, the
  token is gone and the photo must be sent again.

## POST /chat

The assistant speaks Arabic and stays on the subject of food. It asks a few optional
questions before the photo, gives the values of a food, compares two foods and suggests
meals from our own table. It keeps no memory: send back the `state` of its last reply with
every new text, and `null` to start a new talk.

```json
{"text": "غداي مقلوبة لثلاثة", "state": null,
 "today": {"kcal": 900, "protein": 40, "carbs": 110, "fat": 30, "goal_kcal": 2000}}
```

`today` is optional. It is what the user has eaten today according to the backend, and the
assistant needs it to answer "how much is left?".

`photo` is optional too. When a photo is on the screen, send what the last reply of
`/predict` or `/estimate` said about it, so that "how much protein is in it?" and "this is
mandi, not kabsa" are about that photo:
`{"foods": ["kabsa"], "kcal": 640, "protein": 27, "carbs": 70, "fat": 28}`, with the values
of `total.per_person`. Put the food the user has tapped first. When `family` is true, add the
`start` of the people question as `guess`, so that "yes" accepts it.

```json
{
  "text": "سجّلت: مقلوبة، لـ3 أشخاص. قديش حصة الشخص؟ (العادية نحو 450 غ)",
  "choices": ["صغيرة", "عادية", "كبيرة", "تخطي"],
  "cards": [],
  "intent": "tell_food",
  "ready": false,
  "photo": {},
  "changes": [],
  "state": {"turn": 1, "asked": "size", "foods": ["maqluba"]}
}
```

- `text` is ready to show. `choices` are buttons: send the text of the tapped one as the next
  `text`.
- `cards` are foods with their values, for suggestions and for questions about a food:
  `foods` (label and name), `grams`, `kcal`, `protein`, `carbs`, `fat`, `share` (part of the
  usual portion) and `note`.
- `ready: true` means the questions are over. Ask for the photo and send the fields of
  `photo` along with it to `/predict`, for example `{"foods": "maqluba", "people": "3"}`.
- `changes` is filled when a `photo` was sent and the user corrects it. "This is mandi, for
  four people" gives `[{"old": "kabsa", "label": "mandi", "answers": {"people": "4"}}]`. For
  each one, call `/estimate` for the food that is called `old`, with the new `label` and the
  `answers` added to the earlier ones. `label` is the same as `old` when only the amount
  changed, and `not_food` when the user wants that food out of the photo. It understands
  sentences such as "it weighs 300 grams", "I ate half of it", "without the chicken" and
  "remove the salad".
- `goal_kcal` is set when the user asked how many calories a day to eat and answered the
  questions about sex, age, height, weight and activity. The backend may store it.
- `state` is shortened here. Treat it as opaque and send it back unchanged.
- The assistant gives no medical advice. It sends questions about illness, pregnancy and very
  strict diets to a doctor. It leaves out foods with an ingredient the user avoids, but it
  cannot promise that a dish is free of it.

## Errors

| Status | When | Body |
|---|---|---|
| 400 | not an image, no image, or an answer outside the allowed values | `{"detail": "Arabic text"}` |
| 413 | photo larger than 20 MB | `{"detail": "Arabic text"}` |
| 404 | unknown or expired `token`, or no food with this `id` | `{"detail": "Arabic text"}` |
| 422 | wrong JSON types, empty `text` or a `text` over 300 characters | FastAPI validation list |

The Arabic `detail` of 400 and 404 can be shown to the user as it is.

## Time and limits

- `/predict` takes about 5 s on a desktop CPU (i7-10700F, 8 threads), and up to 15 s for a
  table with many dishes. The service uses 4 GB of memory. Set the client timeout to 60 s.
- `/chat` answers in a few milliseconds.
- The service is ready about 7 s after the start. Call `GET /health` until it answers 200
  before sending traffic: the models load first.
- Requests may arrive in parallel, but photos are read one after another: the third of
  three photos sent together waits for the first two.

## Fitting the current Scanner page

The page posts `image` to `/scan` and expects `{top, alternatives}`. The backend can build
that from the largest food until the page shows several foods:

| Scanner | From `/predict` |
|---|---|
| form field `image` | send it on as `file` |
| `top.label` | `foods[0].predictions[0].name` |
| `top.confidence` | `foods[0].predictions[0].confidence` |
| `top.per100` | `foods[0].predictions[0].nutrition.per100` |
| `alternatives` | the other entries of `foods[0].predictions` |
| default of 180 g | `foods[0].estimate.grams` |

`nutrition` is `null` for the few labels without a table entry.

## What can change

This page, the list of foods and the OpenAPI file are written from the running service with
every update, so this link always shows the present state.

- A better model changes numbers and names, never the shape of a reply.
- New fields and new foods can appear. Ignore fields you do not know, and do not treat the
  list of foods as closed.
- A field is never removed or renamed, and never changes its type, within version 1. A test
  stops us from doing it by accident.

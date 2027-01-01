# AI Service

Takes one photo of a meal and returns every food in it: a box around it, its name in
Arabic, and its weight, calories, protein, carbohydrates and fat. A small Arabic assistant
asks a few optional questions before the photo, gives the values of a food and suggests
meals.

It knows 416 foods and drinks: Jordanian and Middle Eastern dishes, dishes from the rest of
the world, everyday food such as eggs, bread, chicken, salad and fruit, and common drinks,
which are counted by the cup.

The contract for the backend is in [docs/api-contract.md](docs/api-contract.md). Older
measurements and the reasons behind the design are in
[docs/experiments.md](docs/experiments.md).

## Setup

Python 3.12. Training needs an NVIDIA GPU with 8 GB. Serving works on a CPU as well.

```
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e training
```

All settings are in `training/configs/default.toml`. The environment variable
`MACROMIND_HOME` replaces the base folder of every path in it, and `MACROMIND_CONFIG` names
another settings file.

## Running

```
.venv/bin/python -m macromind_ai.cli.serve
```

Open http://127.0.0.1:8800. Write what you ate or skip the questions, then drop a photo. The
page shows a green box for every food. Tap a box to see its values, correct its name or
answer a question about it, and the numbers change at once.

Every corrected name is saved with its photo. The retrain button learns from the saved
answers in a few seconds. On the owner page a scale field takes the real weight of a food,
and weighed photos also take part in the next retrain.

### Docker

The image holds the code only. The models are mounted at `/data`:

```
docker build -t macromind-ai .
docker run -p 8800:8800 -v /path/to/macromind-data:/data macromind-ai
```

`/data/models` needs `current.pt`, `tuned.pt`, `meal.pt`, `nutrition.json` and
`intents.npz`. Two public models are downloaded to `/data/huggingface` at the first start.

### Sharing with friends

The app runs two servers in one process. Port 8800 is the full app for the owner. Port 8801
serves friends under a secret path. Friends can send photos, talk to the assistant and
correct names, but they cannot retrain the model or make the server download links. Their
answers wait in a review queue, and nothing they send is used for training until the owner
approves it.

```
mkdir -p ~/.config/systemd/user
cp deploy/*.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now macromind.service macromind-tunnel.service
loginctl enable-linger "$USER"
```

The second service opens a free Cloudflare quick tunnel to port 8801. Its address changes
every time it starts, so the owner page shows the current link with a copy button. The
secret part of the link is kept in the file set by `share.token`. Delete that file and
restart to change it.

## How a photo is read

1. Grounding DINO looks for "food." and its boxes are merged into separate foods, up to six.
2. SigLIP 2 So400m looks at every food. Its last four blocks are trained on our photos, and
   a linear layer on top names the food. Foods that are rare in Jordan need more evidence,
   and foods the user named before the photo need less.
3. The meal model reads the original SigLIP features of the food and of the whole photo, and
   the share of the photo the food covers. It gives the weight and the protein,
   carbohydrates and fat per gram.
4. For a food that looks like its class the values per gram lean on the nutrition table.
5. The answers of the user move the estimate: size of the portion, pieces, cups, oil and how
   many people share the plate.

Calories are always 4 x protein + 4 x carbohydrates + 9 x fat.

## Results

### Names

| test                                          | photos | right | in the first three |
|-----------------------------------------------|--------|-------|--------------------|
| Food-101 test                                 | 25250  | 96%   | 99%                |
| MENA-150 test                                 | 7500   | 91%   | 98%                |
| Everyday foods, photos kept out of training   | 1262   | 93%   | 99%                |
| Foods cut out of phone photos of whole meals  | 3650   | 82%   | 95%                |
| New web photos of our ten Jordanian dishes    | 188    | 95%   | 98%                |
| Web scenes, the food among other things       | 200    | 83%   | 96%                |
| Web photos, the food fills the frame          | 99     | 90%   | 96%                |

The fourth row is the closest to daily use and the hardest: small pieces of food cut out of
real plates. In 88% of them the name was right or the calories per gram were within 20%.
Food and drink are told apart in 99.5% of them.

The model prefers foods that are common in Jordan when two look alike. This helps our own
dishes and costs a little on the public sets, where MENA-150 reaches 93% without it.

When the user says what the food is before the photo, the three web tests together go from
89% to 98%. When the user names the wrong one of two similar dishes they fall to about 57%,
so the name given by the user is strong evidence but the photo can still overrule it.

### Weight and values

Measured on kitchens the model has never seen: one dataset is left out, the model learns
from the others, and this is repeated for all nine. Accuracy is 100 minus the median error
in percent.

| hidden dataset | weight | calories | protein | carbohydrates | fat |
|----------------|--------|----------|---------|---------------|-----|
| lab            | 64     |          |         |               |     |
| cafeteria      | 73     | 63       | 55      | 57            | 47  |
| phone          | 59     | 65       | 52      | 54            | 64  |
| china          | 71     | 64       | 68      | 42            | 50  |
| italy          | 85     |          |         |               |     |
| ecust          | 71     |          |         |               |     |
| acetada        | 77     | 77       | 68      | 71            | 66  |
| omni           | 79     |          |         |               |     |
| flavoria       | 83     |          |         |               |     |
| mean           | 74     | 67       | 61      | 56            | 57  |

Half of the meals are within 25% of their true weight. A single photo does not show the real
size of a plate, so a part of the error cannot be removed by a better model. Large family
trays are underestimated unless the user says how many people share them.

None of these datasets has Jordanian meals weighed on a scale, so the weights of our own
dishes are checked only by eye.

### Assistant

| part                                                    | size          | right |
|---------------------------------------------------------|---------------|-------|
| what the user wants, 17 kinds                           | 84 messages   | 90%   |
| facts kept over a talk: foods, amounts, refusals, meal  | 101 facts     | 87%   |
| suggestions without an ingredient to be avoided         | 750 requests  | 100%  |

The first two rows come from 20 talks in Jordanian Arabic with the usual typing mistakes.
They were written separately from the 2996 training sentences and were not used to improve
anything.

## Training

```
cd training
../.venv/bin/python -m macromind_ai.cli.fetch_food101n
../.venv/bin/python -m macromind_ai.cli.collect_web
../.venv/bin/python -m macromind_ai.cli.fetch_usda
../.venv/bin/python -m macromind_ai.cli.build_nutrition
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_so400m
../.venv/bin/python -m macromind_ai.cli.doubtful
../.venv/bin/python -m macromind_ai.cli.tune
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_food
../.venv/bin/python -m macromind_ai.cli.world
../.venv/bin/python -m macromind_ai.cli.build_weighed
../.venv/bin/python -m macromind_ai.cli.extract_weighed
../.venv/bin/python -m macromind_ai.cli.meal
../.venv/bin/python -m macromind_ai.cli.assistant
```

| command         | what it does                                                         |
|-----------------|----------------------------------------------------------------------|
| build_nutrition | writes calories, protein, carbohydrates and fat per 100 g            |
| extract         | computes the image features of every photo                           |
| doubtful        | lists training photos whose label looks wrong, training skips them   |
| tune            | trains the last blocks of the vision model on our photos             |
| world           | trains the layer that names the food, tests it and saves `model.pt`  |
| build_weighed   | reads the weighed datasets into one list                             |
| extract_weighed | finds the foods in new weighed photos and computes their features    |
| meal            | trains the meal model, `--evaluate` prints the table above           |
| assistant       | trains the part of the assistant that understands what the user wants |

The tests need no model files:

```
for test in tests/test_*.py; do .venv/bin/python "$test"; done
```

## Data

| names                      | photos  | licence                       |
|----------------------------|---------|-------------------------------|
| Food-101                   | 101,000 | research use                  |
| MENA-150                   | 53,087  | CC BY 4.0                     |
| Food-101N, checked labels  | 46,686  | research use                  |
| MyFoodRepo (AIcrowd 2022)  | 16,848  | CC BY 4.0                     |
| web photos collected by us | 12,896  | used here, not redistributed  |

| weights                              | photos | licence         |
|--------------------------------------|--------|-----------------|
| OmniFood8K (omni)                    | 3,000  | CC BY-NC 4.0    |
| DFoodTJ-Nutr (china)                 | 2,454  | CC0             |
| Food Portion Benchmark (lab)         | 2,202  | CC BY-NC 4.0    |
| Nutrition5k (cafeteria)              | 1,592  | CC BY 4.0       |
| FlavoriaFoodWeight1700 (flavoria)    | 1,016  | CC BY 4.0       |
| NutritionVerse-Real (phone)          | 889    | CC BY-NC-SA 4.0 |
| ACETADA (acetada)                    | 708    | CC BY-NC 4.0    |
| ECUSTFD (ecust)                      | 632    | free to use     |
| vlm-food-benchmark (italy)           | 199    | CC BY 4.0       |

Some of them allow noncommercial use only, and that applies to the trained meal model too.

The 2,470 photos of the `web` group have no measured weight. A larger vision model
(qwen3.5 9B) estimated them once, and they teach the meal model how dishes that no dataset
weighs, such as maqluba, usually look. They are never used for testing.

## Nutrition table

`build_nutrition` reads `training/configs/nutrition_map.toml`. Every food has one of four
kinds:

| kind      | meaning                                                          |
|-----------|------------------------------------------------------------------|
| exact     | the same food is in USDA data                                    |
| recipe    | parts of the dish by weight, each part from USDA data            |
| published | measured or published for the dish, mostly from Arab laboratories |
| proxy     | a similar dish, so the values are approximate                    |

Recipes follow a typical home recipe and are estimates, not laboratory values. The usual
portion of each dish is in `training/configs/dishes.toml`. `daheen` has no entry, because
its recipe could not be confirmed.

## Assistant

It runs without a GPU and without the internet, and answers in a few milliseconds. A linear
model decides what the user wants, rules read foods, amounts and ingredients to avoid, and
templates answer. Every number about a food comes from the nutrition table or from the photo
on the screen, so it cannot make one up. It can also work out how many calories a day a
person needs with the Mifflin-St Jeor equation, and it has short answers to common questions
about food, such as how much salt is too much, based on WHO and EFSA advice.

It gives no medical advice. Questions about illness, pregnancy or very strict diets are
answered with the values of the food and a pointer to a doctor or dietitian. For an allergy
it only suggests meals when it knows which of its foods contain that ingredient.

Its sentences are in `training/configs/assistant_ar.toml`, the meals it can suggest in
`meal_ideas.toml`, and the ingredients of every food in `food_tags.toml`.

Icons come from Lucide (ISC licence).

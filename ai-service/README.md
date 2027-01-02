# AI Service

Takes one photo of a meal and returns every food in it: a box around it, its name in
Arabic, and its weight, calories, protein, carbohydrates and fat. A small Arabic assistant
asks a few optional questions before the photo, gives the values of a food and suggests
meals.

It knows 685 foods and drinks: Jordanian and Middle Eastern dishes, dishes from the rest of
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

Two commands are enough, and a GPU is not needed:

```
docker build -t macromind-ai .
docker run -p 8800:8800 -v macromind-data:/data macromind-ai
```

The image holds the code only. The first start downloads the nine model files, 1.2 GB, from
the `ai-models` release of this repository into the volume. Every later start compares the
files with the list of the release, `models.json`, and downloads only what changed. So after
we improve a model, `docker restart` is all it takes. Without internet the service starts
with the files it has.

In a compose file next to the backend:

```yaml
services:
  ai-service:
    build: ./ai-service
    volumes: ["ai-data:/data"]
    expose: ["8800"]
volumes:
  ai-data:
```

The backend then calls `http://ai-service:8800`. The service needs 4 GB of memory and 5 GB
of disk.

Without Docker the same variable turns the download on:

```
export MACROMIND_HOME=/path/to/macromind-data
export MACROMIND_MODELS_URL=https://github.com/snow-arc/MacroMind/releases/download/ai-models
.venv/bin/python -m macromind_ai.cli.serve
```

On the machine that trains the models the variable stays empty, and this command collects
the nine files and writes the list for the next release:

```
.venv/bin/python -m macromind_ai.cli.pack /path/to/release
```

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

1. Our own detector (D-FINE small) draws a box around every food and drink, up to twelve. It is
   trained on 12,290 phone photos of MyFoodRepo with a box around every food, and on 12,007
   photos of our own sources and of COCO where Grounding DINO drew the boxes. When it finds nothing
   clear in a scene, such as a man who eats a donut, it looks again and closer at the three
   places that looked most like food. A box around a whole table gives way to the dishes
   inside it. When one large box has no clear name, the photo is looked at again in four
   overlapping quarters, in case it is a table seen from far.

   Then comes a second look at what the detector was not sure about. These faint boxes count
   only when the food in them has a clear name, so a lettuce leaf or a spoon does not become
   a food. A plate without a clear name gives way to the clear foods that lie on it, and the
   rest of the plate is named again without them. A very crowded photo is also read in
   quarters for this.
2. A linear layer on the vision model decides whether a box holds food at all. People in the
   photo do not matter, but a photo with only a person, a pet or a bar of soap gets an empty
   answer and no suggestions. A box without a clear name has to look even more like food to
   stay.
3. SigLIP 2 So400m looks at every food. Its last four blocks were trained twice on our
   photos, the second time with many more everyday foods. Both versions are kept as two eyes
   on the same model: each has its own linear layer, and the average of their scores names
   the food. SigLIP was trained with text in many languages, so the Arabic and English name
   of every food is compared with the photo too and adds a small vote. Foods that are rare in
   Jordan need more evidence, and foods the user named before the photo need less. Two boxes around the same food become one, the chicken on top
   of a kabsa is a part of the kabsa, small things without a clear name are left out, and
   pieces of one food that lie apart are added up. When a side dish is cut out, the dishes
   around it are painted grey: without this, bread beside a soup was called soup.
4. The meal model reads the original SigLIP features of the food and of the whole photo, and
   the share of the photo the food covers. It gives the weight. It first decides between the
   plate of one person and a family tray, because trays have their own line.
5. Foods that are eaten by the piece (falafel, eggs, bread, fruit, nuts) are counted by a
   second detector that draws a box around every piece. The weight is the count times the
   weight of one piece. When a piece can have several sizes (a slice or a whole pizza, cherry
   or large tomatoes), two things choose: the estimate of the meal model, and words. SigLIP
   was trained with text, so "a slice of pizza" and "a whole pizza" are compared with the
   photo. The same way tells one piece of fried chicken from a heap of it, where counting
   sees only the top. The words are turned into vectors once, when the models are built.
6. Protein, carbohydrates and fat are not guessed from the photo. A food that looks like its
   class gets the values of the nutrition table. The recipe of the dish is then compared with
   what is seen: a small head on the same vision model names the ingredient in each of the
   256 patches of the food, so a maqluba without chicken loses the protein of the chicken and
   a plate with much more of it gains. What is usually hidden, such as the meat in stuffed
   zucchini, stays as in the recipe. A food without a known name is added up from the
   ingredients that are seen, and meat, fish or egg only count there when they are the best
   answer in a good part of the patches. `inside` in the reply lists them with their weight.
7. The service says it is not sure when the name has less than half of the probability or
   scores far below the usual score of its class.
8. The answers of the user move the estimate: size of the portion, pieces, cups, oil and how
   many people share the plate. For a tray the service guesses the number of people, and the
   user accepts or corrects it.

Calories are always 4 x protein + 4 x carbohydrates + 9 x fat.

## Results

### Foods in a photo

Measured on phone photos of MyFoodRepo that were not used for training. A food is found when
its box overlaps the true one by half.

| detector                       | foods found | boxes right | F1 | time on a CPU |
|--------------------------------|-------------|-------------|----|---------------|
| Grounding DINO tiny, "food."   | 67%         | 61%         | 64 | 1.5 s         |
| ours                           | 78%         | 86%         | 82 | 0.2 s         |

With the rest of the service on top, 82% of the 191 foods in these photos are found and 69%
are found with the right name. On 54 photos of Arab tables with several dishes the service
finds 94% of the dishes. Of its boxes 87% are on a dish of our list, and most of the others
are on small things that the list leaves out, such as a lemon or a bowl of pine nuts.

On 420 COCO photos with food among people and things, 402 get an answer. What is left are
mostly photos that nobody would take to count calories: a cat in a fridge, a wedding cake in
a black and white photo, a bag of vegetables.

### Names

| test                                          | photos | right | in the first three |
|-----------------------------------------------|--------|-------|--------------------|
| Food-101 test                                 | 25250  | 96%   | 99%                |
| MENA-150 test                                 | 7500   | 91%   | 98%                |
| Everyday foods, photos kept out of training   | 1354   | 93%   | 98%                |
| The 268 newest foods, web photos kept out     | 2936   | 96%   | 99%                |
| Foods cut out of phone photos of whole meals  | 3000   | 82%   | 95%                |
| New web photos of our ten Jordanian dishes    | 188    | 93%   | 97%                |
| Web scenes, the food among other things       | 200    | 84%   | 92%                |
| Web photos, the food fills the frame          | 99     | 89%   | 99%                |

The fourth row is the closest to daily use and the hardest: small pieces of food cut out of
real plates. In 90% of them the name was right or the calories per gram were within 20%.
Food and drink are told apart in 99.5% of them. In the last three rows the whole service
reads the photo, and the largest food it finds is compared with the true name. When any food
of the photo may match, they are 94%, 89% and 90%. No model has learned from these photos,
but they helped to choose between versions, so the three rows are a little optimistic.

The model prefers foods that are common in Jordan when two look alike. This helps our own
dishes and costs a little on the public sets, where MENA-150 reaches 93% without it.

When the user says what the food is before the photo, the three web tests together went from
89% to 98%, measured with the first eye alone. When the user names the wrong one of two
similar dishes they fall to about 57%, so the name given by the user is strong evidence but
the photo can still overrule it.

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
size of a plate, so a part of the error cannot be removed by a better model.

None of these datasets has Jordanian meals weighed on a scale, so the weights of our own
dishes are checked only by eye, on 38 web photos that no model has learned from. The design
was chosen with these photos, so the numbers are a little optimistic:

| weight against an estimate by eye    | photos | typical error | typical ratio |
|--------------------------------------|--------|---------------|---------------|
| plates for one or two people         | 25     | 23%           | 1.0           |
| family trays                         | 13     | 20%           | 0.8           |

Foods eaten by the piece were counted by eye on 157 photos that no model has learned from,
before any model had seen them. Count times the usual weight of a piece is the true weight
here. The first half helped to choose the limits of the counter, the second half did not:

| weight of foods eaten by the piece | photos | accuracy before | accuracy with the counter |
|------------------------------------|--------|-----------------|---------------------------|
| first half                         | 78     | 36%             | 75%                       |
| second half                        | 79     | 34%             | 75%                       |

### Ingredients, and what is not food

The ingredient head names the right ingredient in 84% of the patches of 2,135 photos that it
did not learn from. Adding up what it sees with fixed values for each ingredient, without
any training on weighed food, gives the protein of 5,614 plates with known values:

| dataset    | plates | typical error, protein per 100 g | error when every plate gets the same value |
|------------|--------|----------------------------------|--------------------------------------------|
| cafeteria  | 1,567  | 1.6 g                            | 4.5 g                                      |
| phone      | 885    | 3.6 g                            | 9.9 g                                      |
| acetada    | 708    | 1.3 g                            | 1.9 g                                      |
| china      | 2,454  | 1.4 g                            | 4.9 g                                      |

On 141 web photos of maqluba, kabsa, biryani, mansaf, couscous, pasta, salad, pizza, stews
and sandwiches, sorted by eye into photos with and without meat before any model had seen
them:

| what the eye sees | photos | meat in the answer, share of the weight | protein per 100 g |
|-------------------|--------|-----------------------------------------|-------------------|
| no meat           | 72     | 0%, more than 5% in four photos         | 2.7 g             |
| a little          | 18     | 14%                                     | 9.4 g             |
| a lot             | 51     | 37%                                     | 11.3 g            |

The whole service was compared with the earlier design, a model that guessed the values from
the photo, on 237 weighed plates from kitchens that design had not seen. The protein is
close to the true value (within 25% or 1 g per 100 g) in 56% of the plates instead of 40%,
the carbohydrates in 51% instead of 38% and the fat in 39% instead of 28%.

Of 91 web photos of people, pets, medicine, shoes, soap and empty rooms, 90 get an empty
answer, and of 605 COCO photos without food 604. Every photo that got an answer was looked
at. The two are a soap package with oats and nuts printed on it and a man who presses a bag
of malt.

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
../.venv/bin/python -m macromind_ai.cli.fetch_plates
../.venv/bin/python -m macromind_ai.cli.detector
../.venv/bin/python -m macromind_ai.cli.fetch_pieces
../.venv/bin/python -m macromind_ai.cli.detector --pieces
../.venv/bin/python -m macromind_ai.cli.said
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_so400m
../.venv/bin/python -m macromind_ai.cli.doubtful
../.venv/bin/python -m macromind_ai.cli.tune
../.venv/bin/python -m macromind_ai.cli.join first_tuned.pt second_tuned.pt
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_food
../.venv/bin/python -m macromind_ai.cli.world
../.venv/bin/python -m macromind_ai.cli.build_weighed
../.venv/bin/python -m macromind_ai.cli.extract_weighed
../.venv/bin/python -m macromind_ai.cli.extract_singles
../.venv/bin/python -m macromind_ai.cli.meal
../.venv/bin/python -m macromind_ai.cli.fetch_inside
../.venv/bin/python -m macromind_ai.cli.inside
../.venv/bin/python -m macromind_ai.cli.assistant
```

| command         | what it does                                                         |
|-----------------|----------------------------------------------------------------------|
| build_nutrition | writes calories, protein, carbohydrates and fat per 100 g            |
| fetch_plates    | downloads photos with a box around every food, adds our own          |
| detector        | trains the model that finds the foods in a photo                     |
| fetch_pieces    | downloads photos with a box around every piece, adds our own         |
| detector --pieces | trains the model that counts the pieces                            |
| said            | turns the words for every size of a piece into vectors               |
| extract         | computes the image features of every photo                           |
| doubtful        | lists training photos whose label looks wrong, training skips them   |
| tune            | trains the last blocks of the vision model on our photos             |
| join            | optional: keeps two tuned versions as two eyes of one model          |
| world           | trains the layer that names the food, tests it and saves `model.pt`  |
| build_weighed   | reads the weighed datasets into one list                             |
| extract_weighed | finds the foods in new weighed photos and computes their features    |
| extract_singles | the same for single foods on full plates                             |
| fetch_inside    | downloads photos with a mask of every ingredient, and without food   |
| inside          | trains the parts that see ingredients and refuse what is not food    |
| meal            | trains the meal model, `--evaluate` prints the table above           |
| assistant       | trains the part of the assistant that understands what the user wants |
| pack            | collects the nine model files that serving needs in one folder       |
| describe        | writes the pages in `docs/` from the running service, see below      |

`describe` keeps the contract for the backend true: it asks the running service for a photo,
the list of foods and the OpenAPI file, and it stops when a field of the reply would
disappear.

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
| LVIS, every piece in a box | 4,632   | CC BY 4.0, photos from COCO   |
| LVIS, photos without food  | 4,061   | CC BY 4.0, photos from COCO   |
| LVIS, food among people    | 4,090   | CC BY 4.0, photos from COCO   |
| FoodSeg103, ingredients    | 7,118   | Apache-2.0                    |
| web photos collected by us | 30,151  | used here, not redistributed  |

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

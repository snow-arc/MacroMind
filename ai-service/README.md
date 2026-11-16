# AI Service

Food image classifier. It is trained on Food-101, Food-101N, MENA-150,
modern web photos of the Food-101 dishes and our own collection of
Jordanian dishes, 257 classes in total.

Our dishes are falafel, tabbouleh, fattoush, mujadara, musakhan, maqluba,
shawarma, sayadieh, makmoura and zarb.

## Setup

Python 3.12 and an NVIDIA GPU.

```
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -e training
```

## Usage

All settings, including the image folder paths, are in
`training/configs/default.toml`.

```
cd training
../.venv/bin/python -m macromind_ai.cli.fetch_food101n
../.venv/bin/python -m macromind_ai.cli.collect_web
../.venv/bin/python -m macromind_ai.cli.extract
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip_b16 \
    --sources food101web food101n moderntest
../.venv/bin/python -m macromind_ai.cli.filter_web --source food101web
../.venv/bin/python -m macromind_ai.cli.filter_web --source food101n
../.venv/bin/python -m macromind_ai.cli.bakeoff
../.venv/bin/python -m macromind_ai.cli.world
```

`fetch_food101n` downloads the 7.9 GB Food-101N archive with curl and keeps
only the photos whose labels were checked by people. `collect_web`
downloads modern photos of the Food-101 dishes. `extract` computes image
features for each backbone and dataset. `filter_web` removes repeated
photos and copies of Food-101 or modern test photos, and for our web photos
also photos of the wrong dish. `bakeoff` compares the backbones on our
dishes only. `world` trains the full 257 class model on the GPU, tests it,
and saves `model.pt` in a new folder under the runs path.

## Web app

```
.venv/bin/python -m macromind_ai.cli.serve
```

Open http://127.0.0.1:8800, drop a food photo and pick the right dish.
Every answer is saved with its photo. You can also type a dish that is not
in the list to add it as a new class, or mark the photo as not food.

The retrain button trains the model again with all saved answers. It takes
a few seconds. The line at the top shows how often the model was right on
your photos, counted before it learned from each one.

## Calories

```
.venv/bin/python -m macromind_ai.cli.fetch_usda
.venv/bin/python -m macromind_ai.cli.build_nutrition
```

`fetch_usda` downloads FNDDS and SR Legacy from FoodData Central.
`build_nutrition` reads `training/configs/nutrition_map.toml` and writes
calories, protein, carbs and fat per 100 g plus a default serving for each
dish. Each dish is one of three kinds:

| kind   | meaning                                               |
|--------|-------------------------------------------------------|
| exact  | the same dish exists in USDA data                     |
| recipe | parts of the dish by weight, each part from USDA data |
| proxy  | a similar dish, shown in the app as approximate       |

Dishes with no reasonable match have no entry, and the app says so instead
of showing a number.

## Results

### All 257 classes

Linear classifier on frozen SigLIP B/16 features, 210393 images.

| test set           | images | accuracy | top 3 |
|--------------------|--------|----------|-------|
| Food-101 test      | 25250  | 92.0%    | 97.9% |
| MENA-150 test      | 7500   | 86.9%    | 96.5% |
| Our dishes, 5 fold | 1891   | 91.8%    | 97.6% |
| Modern photos      | 320    | 91.2%    | 98.4% |

Modern photos are 320 recent web photos of eight Western dishes that are
never used for training. Food-101 photos date from 2014, and before we
added newer photos the model got 50.9% on this set. In our runs Food-101N
alone reached 76.2%, our filtered web photos alone about 90%, and both
together about 91.5%. Adding Food-101N costs about 0.7 points on MENA-150.

### Our ten dishes only

1891 images, 5 fold cross validation, linear classifier on frozen features.

| backbone        | balanced accuracy | accuracy | top 3  |
|-----------------|-------------------|----------|--------|
| SigLIP B/16     | 98.4%             | 98.9%    | 100%   |
| CLIP L/14       | 98.2%             | 98.8%    | 100%   |
| DINOv2 B/14     | 98.0%             | 98.6%    | 99.9%  |
| EfficientNet B3 | 88.9%             | 92.8%    | 99.1%  |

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
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_so400m \
    --sources food101 food101web food101n mena150 jordanian moderntest \
    feedback nutrition5k nutritionverse
../.venv/bin/python -m macromind_ai.cli.doubtful
../.venv/bin/python -m macromind_ai.cli.tune
../.venv/bin/python -m macromind_ai.cli.extract --backbones siglip2_food \
    --sources food101 food101web food101n mena150 jordanian moderntest \
    feedback
../.venv/bin/python -m macromind_ai.cli.world
```

`fetch_food101n` downloads the 7.9 GB Food-101N archive with curl and keeps
only the photos whose labels were checked by people. `collect_web`
downloads modern photos of the Food-101 dishes. `extract` computes image
features for each backbone and dataset. `filter_web` removes repeated
photos and copies of Food-101 or modern test photos, and for our web photos
also photos of the wrong dish. `bakeoff` compares the backbones on our
dishes only. `doubtful` lists the training photos whose label looks wrong,
and training skips them. `tune` trains the last layers of the vision model
on our photos, and the features are then computed again with it. `world`
trains the full 257 class model on the GPU, tests it, and saves `model.pt`
in a new folder under the runs path.

## Web app

```
.venv/bin/python -m macromind_ai.cli.serve
```

Open http://127.0.0.1:8800, drop a food photo and pick the right dish.
Every answer is saved with its photo. You can also type a dish that is not
in the list to add it as a new class, or mark the photo as not food.

The page draws a green box around the food the model found, with the name of
the dish on it. The name follows your answer when you pick another dish.

The retrain button trains the model again with all saved answers. It takes
a few seconds. The score at the top shows how often the model was right on
your photos, counted before it learned from each one. Icons come from
Lucide (ISC license).

Each prediction also estimates the weight of the whole plate from the photo.
The gram slider starts there and a range is shown under it. On the owner
page a scale field takes the real weight of the food in the photo, such as
the weight printed on a package. Weighed photos are used by the next
retrain.

## Sharing with friends

The app runs two servers in one process. Port 8800 is the full app for the
owner. Port 8801 serves friends under a secret path and can only show
predictions and collect answers. Friends cannot retrain the model or make
the server download links. Their answers wait in a review queue, and
nothing they send is used for training until the owner approves it.

```
mkdir -p ~/.config/systemd/user
cp deploy/*.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now macromind.service macromind-tunnel.service
loginctl enable-linger "$USER"
```

Both services start with the computer, even before anyone logs in. The
second one opens a free Cloudflare quick tunnel to port 8801. Its address
changes every time it starts, so the owner page shows the current friends
link with a copy button. The secret part of the link is kept in the file
set by `share.token`. Delete that file and restart to change it.

On the review page, tap every photo whose answer is wrong, then approve the
rest. Photos where the model is confident but the answer disagrees come
first. Approved photos are used by the next retrain.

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

Most Middle Eastern and North African dishes are not in USDA data, so they
are recipes. Their parts and shares follow a typical home recipe, so they
are estimates and not lab values. Water has no calories and is left out of
the parts. All classes have an entry except `daheen`, whose recipe we could
not confirm, and `not_food`. When a dish has no entry the app says so
instead of showing a number.

| kind   | dishes |
|--------|--------|
| exact  | 92     |
| recipe | 71     |
| proxy  | 93     |

## Portions

```
cd training
../.venv/bin/python -m macromind_ai.cli.extract --backbones dinov2_b14 \
    siglip_b16 --sources nutrition5k
../.venv/bin/python -m macromind_ai.cli.portion
```

`portion` trains a small head that predicts the weight and calories of a
dish from one overhead Nutrition5k photo, and tests it on the official test
split of 507 dishes. Each photo is padded to a square first so the whole
plate stays in view.

| backbone    | head    | weight error | calorie error |
|-------------|---------|--------------|---------------|
| none (mean) |         | 121.9 g      | 168.5 kcal    |
| DINOv2 B/14 | linear  | 52.4 g       | 83.1 kcal     |
| DINOv2 B/14 | MLP 512 | 38.5 g       | 65.8 kcal     |
| SigLIP B/16 | linear  | 51.4 g       | 78.8 kcal     |
| SigLIP B/16 | MLP 512 | 41.2 g       | 67.6 kcal     |
| SigLIP 2 So400m/14 | linear  | 45.4 g | 75.1 kcal |
| SigLIP 2 So400m/14 | MLP 512 | 35.9 g | 61.7 kcal |

The Nutrition5k paper reports 40.4 g and 70.6 kcal from the photo alone.
These numbers hold only for the Nutrition5k cafeteria camera.

To test other cameras we use NutritionVerse-Real: 889 iPhone photos of 225
weighed dishes taken from random angles. Its official split keeps all
photos of a dish on one side, 158 dishes for training and 67 for testing.

```
../.venv/bin/python -m macromind_ai.cli.fetch_archive --source nutritionverse
../.venv/bin/python -m macromind_ai.cli.extract --backbones dinov2_b14 \
    siglip_b16 --sources nutritionverse
../.venv/bin/python -m macromind_ai.cli.portion
```

Tested on the NutritionVerse phone photos, DINOv2 B/14 with the MLP head:

| trained on          | weight error | always guessing the mean |
|---------------------|--------------|--------------------------|
| Nutrition5k         | 219.5 g      | 241.5 g                  |
| NutritionVerse      | 120.5 g      | 185.5 g                  |
| both                | 127.8 g      | 218.9 g                  |

A model trained only on Nutrition5k is barely better than guessing on phone
photos. A few hundred photos from the same kind of camera cut the error
almost in half. The test dishes weigh 426 g on average.

ASA24 portion images can be downloaded with `fetch_archive` but are not
used yet. Their food codes come from FNDDS 2007-2008 and only half of them
exist in the current FNDDS, so their weights cannot be checked.

## Item weights

```
../.venv/bin/python -m macromind_ai.cli.fetch_hf --source fpb
../.venv/bin/python -m macromind_ai.cli.extract_items
../.venv/bin/python -m macromind_ai.cli.items
```

Food Portion Benchmark (CC BY-NC 4.0) has 14,083 photos of Central Asian
dishes in 138 classes, such as rice, plov, doner, bread and kebab. Every
food item has a box and a weight measured in a lab, and each food was
photographed in several portion sizes. `items` crops every item, adds the
size of its box, and trains a small head to predict its weight. Items with
no recorded weight are skipped.

The official validation split shows the same portions as the training
split from other angles, so we also hold out whole portions that the model
never sees in training. SigLIP B/16 with the MLP head:

| test                            | mean item | error          | median error |
|---------------------------------|-----------|----------------|--------------|
| official validation split       | 221 g     | 49.9 g (23%)   | 36.3 g       |
| portions never seen in training | 221 g     | 66.7 g (30%)   | 49.9 g       |
| NutritionVerse phone photos     | 112 g     | 100.4 g (89%)  | 90.4 g       |

Knowing only the average portion of each food gives 108.5 g on the unseen
portions, so the model does learn amounts. It learns them for one kitchen
and camera setup, though, and its gram scale does not carry over to other
photos. NutritionVerse-Real weighed each food item once and reused it, so
every item type there has a single weight. We use it only as a test of
other cameras.

### Finding the items

The item head needs a box around each food. We tested two detectors on the
FPB validation split and on NutritionVerse, where a box counts when its IoU
with a labelled box is at least 0.5.

| detector                 | test           | items found | boxes right |
|--------------------------|----------------|-------------|-------------|
| FPB YOLOv12-M at 0.25    | FPB validation | 92.0%       | 89.2%       |
| FPB YOLOv12-M at 0.25    | NutritionVerse | 41.5%       | 61.6%       |
| OWLv2, food prompts, 0.2 | FPB validation | 65.7%       | 35.6%       |
| OWLv2, food prompts, 0.2 | NutritionVerse | 61.4%       | 47.8%       |

The FPB model also predicts a weight for each box. On the same boxes our
item head is more accurate. The FPB paper reports 90.95 g on its test split.

| weights             | test           | item error    | plate error   |
|---------------------|----------------|---------------|---------------|
| FPB model           | FPB validation | 108.8 g (49%) | 235.1 g (44%) |
| FPB boxes, our head | FPB validation | 48.0 g (22%)  | 136.6 g (25%) |
| FPB model           | NutritionVerse | 134.4 g (92%) | 246.9 g (73%) |
| FPB boxes, our head | NutritionVerse | 105.6 g (72%) | 218.8 g (65%) |

The FPB detector finds most items in its own lab but less than half in
another kitchen. On our own photos it often split one dish into several
boxes or found nothing, so the app does not use item boxes yet. The FPB code
is under AGPL-3.0. It was run from a separate folder for this test only, and
none of it is in this repository.

## Weight in the app

```
../.venv/bin/python -m macromind_ai.cli.weights
```

`weights` trains a head that predicts the weight of the whole plate from the
full photo, padded to a square. It uses all of Nutrition5k and
NutritionVerse-Real plus every photo weighed in the app, and saves
`models/weight.pt`. The app retrains it together with the classifier.

A model trained in one kitchen does not carry its gram scale to another, so
the app learns the owner's kitchen from weighed photos. We measured this on
NutritionVerse: train on Nutrition5k, add a few weighed photos of other
NutritionVerse dishes, and test on its 67 test dishes, which weigh 426 g on
average. Each number is the mean of five random draws, and draws can differ
by 20 g or more.

| weighed photos | learned correction factor | photos added to training |
|----------------|---------------------------|--------------------------|
| 0              | 275 g                     | 275 g                    |
| 3              | 309 g                     | 190 g                    |
| 10             | 182 g                     | 166 g                    |
| 40             | 194 g                     | 152 g                    |
| 158            | 190 g                     | 144 g                    |

Training on all NutritionVerse training dishes without Nutrition5k gives
112 g. Adding weighed photos to training beats a correction factor and keeps
improving with more photos. Together they count as about 1000 training
rows, so each one is repeated between 10 and 100 times. The range shown in
the app follows these errors: 60% with no weighed photos, 50% from 3, 45%
from 10 and 40% from 40.

NutritionVerse-Real is licensed CC BY-NC-SA 4.0, so a weight model trained
on it can only be shared for noncommercial use under the same license.

## Finding the food

Before recognition the app looks for the food with Grounding DINO tiny
(`IDEA-Research/grounding-dino-tiny`, Apache-2.0), asked for "food.". It
takes the union of all boxes it finds, adds a 15% margin and crops the photo
to it. The photo stays whole when the boxes cover 80% of it or more, or when
nothing is found. The weight head still sees the whole photo, because on 150
FPB photos cropping raised its error from 169 g to 202 g. The settings are
in the `[crop]` section of `configs/default.toml`, and the detector adds
about 0.4 GB of GPU memory.

The reply of `/predict` gives the place of the food in `box`: left, top,
right and bottom as fractions of the upright photo, before the margin is
added. It is null when nothing was found or the photo is not food.

We chose the union over the single best box on 450 development photos, 150
each from FPB training, Food-101 test and MENA-150 test:

| policy         | FPB | Food-101 | MENA-150 | total |
|----------------|-----|----------|----------|-------|
| whole photo    | 29  | 142      | 130      | 301   |
| best box       | 55  | 132      | 130      | 317   |
| union of boxes | 48  | 141      | 132      | 321   |

Results on our three fixed tests, sent to the app itself:

| test                                   | photos | whole photo | cropped |
|----------------------------------------|--------|-------------|---------|
| web photos, the food fills the frame   | 99     | 80          | 81      |
| scenes, the food among other things    | 200    | 135         | 148     |
| FPB trays, dishes among our classes    | 85     | 11          | 41      |

The scene test has 200 web photos of a dish on a table among other things:
40 of our dishes, 80 MENA-150 and 80 Food-101. Every photo was checked by
eye before the model saw it, and compared with all training photos to
exclude copies.

On the FPB trays the calorie error went from 55% to 59% while recognition
improved. The grams are the same in both runs, 127 g against a true mean of
206 g. The wrong dishes were denser, 316 kcal per 100 g against a true 271,
and that hid part of the missing grams. With cropping the app picks 266, so
the error left is the gram error alone.

## A larger backbone

Recognition and weight now share SigLIP 2 So400m/14 (`ViT-SO400M-14-SigLIP2`
from open_clip, webli weights) instead of SigLIP B/16. Only the image tower
is loaded, in half precision, so it takes about as much GPU memory as the
old model did. We first compared three backbones on a development set of
39,478 photos and moved on because the larger one won on every test.

| test                                    | photos | SigLIP B/16 | SigLIP 2 So400m |
|-----------------------------------------|--------|-------------|-----------------|
| Food-101 test                           | 25250  | 92.0%       | 95.3%           |
| MENA-150 test                           | 7500   | 86.9%       | 89.5%           |
| Our dishes, 5 fold                      | 1891   | 91.8%       | 94.4%           |
| Modern photos                           | 320    | 91.2%       | 91.2%           |
| new web photos of our ten dishes        | 188    | 147         | 154             |
| web photos, the food fills the frame    | 99     | 81          | 84              |
| scenes, the food among other things     | 200    | 148         | 154             |
| FPB trays, dishes among our classes     | 85     | 41          | 55              |

The last four rows are sent to the app itself with cropping on. The test of
our ten dishes has 20 new web photos of each, except makmoura with 12 and
zarb with 16, because no more distinct photos could be found. Every photo
was checked by eye before the model saw it and compared with all training
photos and the other tests to exclude copies. Zarb (8 of 16) and makmoura
(5 of 12) are still the weakest, and they have the fewest training photos.

The weight head trained on Nutrition5k and NutritionVerse together now
misses by 38.7 g on Nutrition5k and 101.5 g on NutritionVerse, against
46.0 g and 119.9 g before. On the FPB trays the gram error stays near 57%,
and the shown range holds the true weight for 50 of 96 photos instead of 34.

## Fewer training passes

The head used to train for 40 passes over the data, and that was too many.
We chose the number by five fold cross validation on the training photos
alone, so no test photo took part in the choice:

| passes | our dishes | MENA-150 | Food-101 |
|--------|------------|----------|----------|
| 40     | 95.4%      | 73.2%    | 92.8%    |
| 10     | 96.6%      | 75.8%    | 93.8%    |
| 5      | 96.5%      | 76.7%    | 94.0%    |
| 3      | 96.1%      | 76.4%    | 94.1%    |

With 5 passes the answers are also less overconfident, so `app.confident`
moved from 0.65 to 0.5, which keeps the share of confident answers on our
dishes about the same, 96% and 97%. On the 188 web photos of our ten
dishes, wrong answers given with confidence fell from 18 to 6.

Results on the fixed tests, sent to the app itself:

| test                                    | photos | 40 passes | 5 passes |
|-----------------------------------------|--------|-----------|----------|
| new web photos of our ten dishes        | 188    | 154       | 169      |
| web photos, the food fills the frame    | 99     | 84        | 87       |
| scenes, the food among other things     | 200    | 154       | 175      |
| FPB trays, dishes among our classes     | 85     | 55        | 51       |

Zarb went from 8 to 11 of 16, makmoura from 5 to 7 of 12 and sayadieh from
12 to 17 of 20. The FPB trays are the only test that did not improve.

## Mislabeled training photos

The public training photos were collected from the web, and some of them
carry the wrong name. A cartoon elephant, an oven and a bag of spice are
all filed as dishes in MENA-150. `doubtful` splits these photos into four
parts and scores each part with a model trained on the others. It lists a
photo when its own label is not among the five best guesses, or when the
model is more than 80% sure of another dish.

The list is the text file set by `doubt.list`, one photo per line. No photo
is deleted, and removing a line brings its photo back into training. It
holds 8074 of 175416 photos: 4484 from MENA-150, 1765 from Food-101, 1775
from Food-101N and 50 from our own web photos. We looked at 48 random
photos from its MENA-150 part, and about 40 were clearly wrong.

The learning rate of the head now also falls to zero during its 5 passes.
Before that, two runs on the same photos could differ by half a point.

| test               | images | before | after |
|--------------------|--------|--------|-------|
| MENA-150 test      | 7500   | 91.3%  | 93.2% |
| Our dishes, 5 fold | 1891   | 96.5%  | 97.3% |
| Food-101 test      | 25250  | 96.6%  | 96.7% |
| Modern photos      | 320    | 97.8%  | 97.8% |

We chose the two limits on one half of the MENA-150 test photos. The other
half, which took no part in the choice, went from 91.3% to 93.1%.

Results on the fixed tests, sent to the app itself:

| test                                    | photos | before | after |
|-----------------------------------------|--------|--------|-------|
| new web photos of our ten dishes        | 188    | 169    | 170   |
| web photos, the food fills the frame    | 99     | 87     | 90    |
| scenes, the food among other things     | 200    | 175    | 176   |
| FPB trays, dishes among our classes     | 85     | 51     | 53    |

## Training the last layers of the vision model

Until here the vision model was used as it came, and only the layer on top
of it learned from our photos. `tune` also trains its last 4 blocks out of
27, together with the pooling layer after them, and saves them to
`tune.model`.

One pass shows up to 100 photos of every class, each one cropped, flipped
and recolored at random. A photo is used at most 3 times in a pass, so
dishes with few photos are seen almost as often as the others. The training
starts from the trained head, makes 4 passes, and at the end mixes 70% of
the new weights with 30% of the original ones. It takes about 35 minutes
and 3 GB of memory on an RTX 3060, and computing the features again takes
48 minutes.

| test          | images | before | after |
|---------------|--------|--------|-------|
| MENA-150 test | 7500   | 93.2%  | 93.7% |
| Food-101 test | 25250  | 96.7%  | 96.8% |
| Modern photos | 320    | 97.8%  | 98.4% |

Results on the fixed tests, sent to the app itself:

| test                                    | photos | before | after |
|-----------------------------------------|--------|--------|-------|
| new web photos of our ten dishes        | 188    | 170    | 174   |
| web photos, the food fills the frame    | 99     | 90     | 88    |
| scenes, the food among other things     | 200    | 176    | 180   |
| FPB trays, dishes among our classes     | 85     | 53     | 60    |

The gain is small. We chose the number of passes and the mix on one half of
the MENA-150 test photos. The other half went from 93.3% to 93.7%. The 5
fold test of our own dishes is not fair any more, because the vision model
has now seen those photos, so the 188 new web photos judge them instead.

The weight head still uses the original layers, so the gram estimates did
not change. Both share the first 23 blocks, and the second copy of the last
ones takes 0.15 GB of GPU memory. Setting `world.backbone` back to
`siglip2_so400m` returns to the original layers, with a head trained on
their features.

## Results

### All 257 classes

Linear classifier on SigLIP 2 So400m/14 features, with its last 4 blocks
trained on our photos, 202322 images.

| test set                | images | accuracy | top 3 |
|-------------------------|--------|----------|-------|
| Food-101 test           | 25250  | 96.8%    | 99.4% |
| MENA-150 test           | 7500   | 93.7%    | 98.8% |
| Our ten dishes, new web | 188    | 92.6%    | 98.9% |
| Modern photos           | 320    | 98.4%    | 99.7% |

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

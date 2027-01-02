# Experiments

How the service got to its present form, oldest first. The numbers here belong to the
versions they were measured on. The present numbers are in the README.

## Our ten dishes only

1891 images, 5 fold cross validation, linear classifier on frozen features.

| backbone        | balanced accuracy | accuracy | top 3  |
|-----------------|-------------------|----------|--------|
| SigLIP B/16     | 98.4%             | 98.9%    | 100%   |
| CLIP L/14       | 98.2%             | 98.8%    | 100%   |
| DINOv2 B/14     | 98.0%             | 98.6%    | 99.9%  |
| EfficientNet B3 | 88.9%             | 92.8%    | 99.1%  |

## Weight of a whole plate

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

## First weight head of the app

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

## Two eyes

With 75 everyday foods, 9 drinks and 23,623 foods cut out of phone photos in
the training set, the last layers were trained a second time. The new version
is better on phone photos and a little worse on our ten dishes, and the two
make different mistakes. Keeping both, each with its own linear layer, and
averaging their scores gives the best of the two:

| test                                      | photos | first | second | both  |
|-------------------------------------------|--------|-------|--------|-------|
| foods cut out of phone photos             | 3650   | 82.1% | 85.1%  | 84.4% |
| everyday foods                            | 1354   | 91.4% | 92.1%  | 92.1% |
| Food-101 test                             | 25250  | 96.6% | 96.7%  | 96.8% |
| MENA-150 test                             | 7500   | 93.0% | 93.1%  | 93.1% |

The first 23 blocks are shared, so the second eye adds about 15% to the time
of this step. One linear layer on the features of both eyes together was not
better than two separate ones.

## When to say "I am not sure"

Most foods that are not among our classes still get a name with more than
half of the probability. Their score is low for that class, though. The
service now compares the score with the median score of the same class on
training photos and wants at least 72% of it. Foods with the same protein,
the same starch and about the same calories count together, because mixing up
two kinds of chicken with rice changes nothing in the values.

| rule                         | right names kept | unknown foods named |
|------------------------------|------------------|---------------------|
| probability of 0.5           | 97%              | 60%                 |
| and 72% of the usual score   | 95%              | 45%                 |

## Trays and foods eaten by the piece

The meal model used to see one plate like the other. Family trays came out at
less than half of their weight, and eight balls of falafel at four times
theirs. A larger vision model (Qwen 3.5, 9B) then looked at web photos of our
dishes once more: it counted the pieces in 1,388 photos and said for how many
people the food is in 1,252. It had counted pieces with a median error of 10%
against our own count.

Adding these photos to the others helped the trays but made single plates
worse, and the reason was the counted foods. Now they have their own part:

- a switch tells a tray from the plate of one person, and trays have their
  own line,
- another line counts the pieces, and the weight is the count times the usual
  weight of one piece,
- the counted photos no longer teach the line for plates.

| model                                | nine hidden datasets | eye: plates | eye: trays |
|--------------------------------------|----------------------|-------------|------------|
| before                               | 74%                  | 28%         | 58%        |
| all photos in one line               | 71%                  | 26%         | 36%        |
| switch, tray line and counting line  | 74%                  | 23%         | 20%        |

The first column is the accuracy for weight, higher is better. The others are
the median error against our own estimate of 38 web photos, lower is better.

## Our own food detector

Grounding DINO finds food without training, but it takes half of the time of
a photo on a CPU and often draws one box around a whole plate. D-FINE small
was trained instead, in two rounds.

The first round used 12,290 MyFoodRepo photos and 4,694 photos of our own
sources, where the box was drawn around everything Grounding DINO had found.
It looked good on the phone photos and failed on Arab tables with several
dishes: the big boxes taught it to put one box around the whole table. We saw
this only by looking at the photos, and then marked the right boxes in 54 of
them.

For the second round the boxes of Grounding DINO on our photos were kept
apart, its limit was raised from 0.25 to 0.3, and the number of our photos was
doubled. Training went on from the first model for 4 passes of 16 minutes.

| detector               | phone photos, F1 | Arab tables, F1 | dishes put in one box |
|------------------------|------------------|-----------------|-----------------------|
| Grounding DINO, 0.25   | 64               | 93              | 1                     |
| Grounding DINO, 0.3    |                  | 97              | 0                     |
| ours, first round      | 83               | 43              | 15                    |
| ours, second round     | 82               | 90              | 0                     |

The right boxes of the Arab tables were picked from boxes that the detectors
had drawn, mostly Grounding DINO, so that column is kind to it.

The third round was for plates with many small foods, such as a mezze board,
that stayed one box. A 9B vision model drew and named boxes on 393 of them, 60
were kept for the test, and training went on for 5 passes. The boxes of this
model are not exact, so the last column is a comparison and not a true score.

| detector, limit 0.5    | phone photos, F1 | Arab tables, F1 | tables all right | mixed plates, F1 |
|------------------------|------------------|-----------------|------------------|------------------|
| second round           | 82               | 85              | 35 of 54         | 57               |
| third round            | 83               | 89              | 38 of 54         | 60               |

On our web photos of single dishes the third round names two or three fewer
photos in a hundred when only the largest box counts, and as many as before
when every box counts: it now finds the rice beside the salmon as well.

## Counting every piece

The line that guessed the number of pieces from the features was fine for the
foods it was taught and wrong elsewhere: 17 almonds came out as 141 g. A second
D-FINE was trained to draw a box around every piece, on LVIS photos in which
people marked every piece and on boxes of Grounding DINO that agree with a
count by a larger model. 133 photos were counted by eye before any model had
seen them.

| foods eaten by the piece       | count within 25% | weight, accuracy |
|--------------------------------|------------------|------------------|
| one linear line                | 34% to 48%       | 34% to 36%       |
| box around every piece         | 51% to 62%       | 75%              |

## Words for the size of a piece

A whole pizza in front of a man far from the camera was counted as one slice
of 90 g, and two cherry tomatoes as two large ones of 250 g. The image side of
SigLIP was trained together with a text side, so a photo can be compared with
words without any training. On 68 pizzas sorted by eye, all 12 photos with one
or two slices were closer to "a slice of pizza" than any of the 56 others.

Words alone were worse than the estimate of the weight on foods where the
sizes differ less, so they only add a small cost. Measured on weights that we
had estimated by eye:

| foods with several sizes                | accuracy | wrong by more than 3 times |
|-----------------------------------------|----------|----------------------------|
| counted foods, estimate only            | 79%      | 6%                         |
| counted foods, estimate and words       | 79%      | 4%                         |
| side foods, estimate only               | 75%      | 17%                        |
| side foods, smaller sizes more likely   | 79%      | 5%                         |

The last row is the rule that food beside the main dish is usually small or
cut: 70% of the estimate is used to choose its size. The main dish as a ruler
for the size of side foods was tried first and was much worse.

## Values that are facts, not guesses

The meal model used to guess protein, carbohydrates and fat from the photo, and
the nutrition table pulled the guess towards the known food by at most 70%. On
the plates it was trained on this looked very good. With real photos the rest
of the guess was enough to give pineapple nine grams of protein per 100 g.

Three ways were compared on 237 weighed plates from four kitchens. For the
guess the kitchen of the plate was always left out of the training.

| values per 100 g, close to the truth        | protein | carbohydrates | fat |
|---------------------------------------------|---------|---------------|-----|
| guess from the photo                        | 40%     | 38%           | 28% |
| table, moved by the ingredients seen        | 56%     | 51%           | 39% |

Close means within 25%, or 1 g of protein, 2 g of carbohydrates and 1 g of fat.

The ingredient head is trained on FoodSeg103. Its mistakes are steady: it
calls falafel meat in most photos. So a dish is not compared with its recipe
directly but with what the head usually sees in 24 photos of the same dish.
Looking at the photos gave the rest of the rules. Meat is taken out of rice
dishes and stews when it is not seen, but not out of bread, wraps and dishes
covered by tahini. Meat is added to rice, pasta, salads and pizza, but not to
sweets and soups.

On the way two errors of the data were found. In NutritionVerse-Real one
chicken item has 64% carbohydrates, so its plates look wrong for every honest
model. And 37 foods of our own table were poor matches in USDA data: kabsa had
5.7 g of protein instead of 8.2 g, and a chicken sandwich 21.8 g instead of 17 g.
Now the table and the sum of the ingredients differ by 0.9 g of protein per
100 g for half of the 428 foods.

## What is not food

A linear layer on the original SigLIP features decides it. The first one was
trained with 31,000 foods of our sources against 25,000 cut-outs of COCO
photos without food, and it looked perfect: no answer for 91 new web photos of
people, pets, soap and rooms. Then we looked at the photos it had refused. A
pizza in front of a man had a chance of 9%, a hot dog in a hand 5%. Every photo
without food had come from COCO, so the layer had learned the look of COCO
photos and not the look of food.

2,073 COCO photos with food among people and things were added on the other
side, with a share of 40%. The 420 photos with food and 605 photos without
food below are COCO photos that no version has learned from. Every photo that
got an answer was looked at, and 15 of the 620 photos listed as empty turned
out to hold food.

| what is refused or answered by mistake        | COCO only as "no food" | with COCO foods |
|-----------------------------------------------|------------------------|-----------------|
| foods in COCO photos refused by the layer     | 41%                    | 1.7%            |
| photos without food that get an answer, COCO  | 0 of 605               | 1 of 605        |
| photos without food that get an answer, web   | 0 of 91                | 1 of 91         |

The COCO photo shows a man who presses a bag of malt, the web photo a soap
package with oats and nuts printed on it. A name that is sure needs little
proof from this layer, a food without a name needs much more.

Small foods in large scenes had a second problem: the detector found nothing
clear and the whole photo became the box. Now it looks again at the three
places that looked most like food, 1.5 times as wide as the faint box. A donut
in the mouth of a man went from a box around the whole photo to a box around
the donut.

## Ten strict readers

Our own test photos were kinder than real life. So 280 photos were taken from
an image search with 42 everyday queries in Arabic and English, such as "what I
ate today", "family dinner table" and "nuts in a small bowl", without looking at
them. Ten readers, each a separate language model with eyes, first wrote down
what they saw in the 203 photos with food: names, grams, calories and protein.
Only then did they see the answers of the service and judge them. At last we
looked at every photo ourselves.

| 203 photos, service of 2 January          | all photos | one to three foods |
|-------------------------------------------|------------|--------------------|
| trust of the readers, 0 to 10             | 3.5        | 4.4                |
| foods that got a box                      | 50%        | 85%                |
| total weight within 30% of the reader     | 29%        | 37%                |
| total protein within 30% of the reader    | 24%        | 26%                |
| photos with meat or egg that is not there | 58         | 15                 |

This was much worse than our tests had promised, and looking at the photos
showed why:

- A table with 27 dishes came back as one box. The detector had found most of
  the dishes, but our own rule dropped boxes under 3% of the largest box, and
  the largest box was the table.
- Unknown food got a little meat and egg. The ingredient head gives every
  patch a small chance for every ingredient, and 256 small chances added up to
  "59 g of meat" in a plate of potatoes.
- A heap of fried chicken was counted as one piece of 90 g.

## A second look at faint boxes

After the first ten readers the biggest loss was foods that share a table or a plate. The
detector did see them: in a photo with 27 dishes it gave 16 boxes above 0.4, and our limit
was 0.5. Lowering the limit also let in spoons, napkins and lettuce leaves. So we let the
name decide. A box between 0.25 and 0.5 counts only when its food has a clear name. The
names that the readers wrote down for the 203 photos tell how well this works:

| rule                                           | foods found | names right | F1 |
|------------------------------------------------|-------------|-------------|----|
| one limit of 0.5                               | 34%         | 54%         | 42 |
| faint boxes with a clear name                  | 38%         | 55%         | 45 |
| and quarters when 12 or more boxes are seen    | 40%         | 53%         | 46 |
| quarters for every photo                       | 42%         | 52%         | 47 |

The names are compared as words, so the numbers are low and only good for comparing. Reading
every photo in quarters finds a little more, takes four times longer and adds wrong boxes on
our Arab tables, so only very crowded photos get it. The training photos of the detector got
2,017 COCO photos with food among people and things as well. On 407 such photos kept for
testing its F1 went from 64 to 75, and on the Arab tables with the new rules from 92 to 93.

## 268 more foods

MyFoodRepo has 60 common foods that our list of 417 did not know, such as tofu, leek and
salami. SigLIP was trained with text, so we first asked it to name them without any
training: 30% of 867 phone photos were right among 681 names, and 47% in the first three.
That was too little, so the foods were learned from photos like all the others.

About 90 photos for each food came from an image search in English and Arabic. Arabic words
have many meanings: the search for persimmon also brought air compressors, and the one for
celery brought papers from universities. A photo stayed only when its own name was among
the three best of all names, no text like "a line drawing" or "a building" was closer, and
it was no copy of another photo or of a test photo. 17,255 of 24,469 photos stayed, and we
looked at samples of them. The values come from USDA data, as an entry or as a recipe.

| test, photos kept out of training       | photos | 417 names | 685 names |
|------------------------------------------|--------|-----------|-----------|
| the new foods, web photos                | 2,936  | 0%        | 96%       |
| the new foods, cut out of phone photos   | 231    | 0%        | 66%       |
| everyday foods                           | 1,354  | 94%       | 93%       |
| foods cut out of phone photos            | 2,769  | 84%       | 83%       |
| MENA-150                                 | 3,000  | 91%       | 91%       |
| Food-101                                 | 3,000  | 96%       | 96%       |

What the old foods lose is mostly between names that mean nearly the same, such as
biscuits and shortbread.

## What did not help

- Teaching the ingredient head with the names of 12,000 of our own photos,
  where each dish only says which ingredients are possible. It stopped calling
  falafel meat, and it also stopped seeing the chicken in maqluba.
- Adding 789 single foods cut out of phone photos to the meal model: accuracy
  for weight on hidden kitchens fell from 74% to 72%.
- Teaching the meal model with 3,064 tray photos of the lab where every food
  has its own weight. Side foods on new trays of the same lab went from 51% to
  69%, and on phone photos of a kitchen it had not seen from 54% to 35%. It
  had learned the trays. Phone photos used the same way made the lab worse.
- Pulling the grams per area of the foods in one photo towards each other: no
  strength and no power of the area helped on the lab trays or on the phone
  photos.
- Letting the ingredients choose between names that are not sure: on 1,554
  photos the first name stayed right in 50%. Both look at the same features.
- Shrinking the vision model to 8 bits on a CPU makes it 1.5 times faster and
  ruins the names: none of 20 photos kept its first name. Shrinking only the
  attention inputs keeps the names and saves 10%.
- Counting pieces with Grounding DINO boxes: median error 35%, against 25% for
  one linear line on the features.
- Letting a 4B language model write the answers of the assistant: 36 seconds
  for an answer on a CPU, and it added ingredients that are not in the dish.

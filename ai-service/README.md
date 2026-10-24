# AI Service

Food image classifier. It is trained on Food-101, MENA-150 and our own
collection of Jordanian dishes, 256 classes in total.

Our dishes are falafel, tabbouleh, fattoush, mujadara, musakhan, maqluba,
shawarma, sayadieh, makmoura and zarb.

## Setup

Python 3.12 and an NVIDIA GPU.

```
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

All settings, including the image folder paths, are in
`training/configs/default.toml`.

```
cd training
../.venv/bin/python -m macromind_ai.cli.extract
../.venv/bin/python -m macromind_ai.cli.bakeoff
../.venv/bin/python -m macromind_ai.cli.world
```

`extract` computes image features for each backbone and dataset in the
config. `bakeoff` compares the backbones on our dishes only. `world` trains
the full 256 class model on the GPU, tests it, and saves `model.pt` in a new
folder under the runs path.

## Results

### All 256 classes

Linear classifier on frozen SigLIP B/16 features, 155978 images.

| test set           | images | accuracy | top 3 |
|--------------------|--------|----------|-------|
| Food-101 test      | 25250  | 92.0%    | 97.8% |
| MENA-150 test      | 7500   | 88.1%    | 96.9% |
| Our dishes, 5 fold | 1891   | 92.3%    | 97.7% |

### Our ten dishes only

1891 images, 5 fold cross validation, linear classifier on frozen features.

| backbone        | balanced accuracy | accuracy | top 3  |
|-----------------|-------------------|----------|--------|
| SigLIP B/16     | 98.4%             | 98.9%    | 100%   |
| CLIP L/14       | 98.2%             | 98.8%    | 100%   |
| DINOv2 B/14     | 98.0%             | 98.6%    | 99.9%  |
| EfficientNet B3 | 88.9%             | 92.8%    | 99.1%  |

# AI Service

Image classifier for Jordanian dishes. It currently knows ten classes:
falafel, tabbouleh, fattoush, mujadara, musakhan, maqluba, shawarma,
sayadieh, makmoura and zarb.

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
```

`extract` computes image features for each backbone listed in the config.
`bakeoff` compares the backbones with 5 fold cross validation and saves the
results in a new folder under the runs path.

## Results

1891 images, 5 fold cross validation, linear classifier on frozen features.

| backbone        | balanced accuracy | accuracy | top 3  |
|-----------------|-------------------|----------|--------|
| SigLIP B/16     | 98.4%             | 98.9%    | 100%   |
| CLIP L/14       | 98.2%             | 98.8%    | 100%   |
| DINOv2 B/14     | 98.0%             | 98.6%    | 99.9%  |
| EfficientNet B3 | 88.9%             | 92.8%    | 99.1%  |

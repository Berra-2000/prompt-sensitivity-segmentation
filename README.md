# prompt-sensitivity-segmentation
A controlled comparative analysis of text prompt sensitivity and robustness in image segmentation models.


# Prompt sensitivity in tomato segmentation

Research repository for a controlled comparison of SAM 3, Grounding DINO + SAM 2.1 and YOLOE-26 on Laboro Tomato.

**Status** • Pilot completed in Colab. The main study is a draft awaiting review. GPU adapters have not been validated in this package. No full-dataset results are reported.

## Research question

How does adding “all” to “tomatoes” change foreground IoU across models on the same images? The primary endpoint is the paired difference between models in the P5 minus P2 change. A separate measure compares predicted masks across prompts.

## Repository guide

- [Pilot notes](docs/pilot.md) and [historical summaries](results/pilot/) cover 20 images, five prompts and 300 evaluations. The pilot notebook is a cleaned reconstruction.
- [Scientific rationale](docs/prompt_rationale.md) maps the prompts to research questions and prior readings.
- [Study protocol](docs/Laboro_Deney_Plani_v02.md) and [configuration](configs/Laboro_Promptlar_v02.json) cover 643 development and 161 held-out images.
- [Colab and analysis instructions](docs/runbook.md) describe approval gates, inputs, outputs and limitations.

## Offline checks

Use Python 3.11 or later. From the repository root run the commands below. These checks use synthetic data and do not load model weights.

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy Pillow
python -m src.experiment
python -m unittest discover -s tests -v
~~~

The main plan covers 38,592 image–model–prompt records. Additional arms are separate. Keep datasets, models, credentials and generated masks outside Git. Clear notebook outputs before committing.

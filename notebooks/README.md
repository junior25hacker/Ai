# Notebooks

`train_colab.ipynb` trains and quantizes the model on a free Google Colab GPU.

Before you run it:
1. Prepare your data locally: `data/processed/labels.csv` and `data/processed/images/`.
2. Zip that folder and upload it to Google Drive as `cocoagrade_data.zip`
   (or upload the files into `MyDrive/cocoagrade_data/`).
3. Open the notebook in Colab, choose **Runtime > Change runtime type > T4 GPU**,
   and run the cells from top to bottom.
4. The last cell copies the quantized model and reports to your Drive folder
   `cocoagrade_models/`.

Run a quick local test before using Colab (see the main README Quick start).

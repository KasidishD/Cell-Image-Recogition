# HMEC Fluorescence Image Analysis  
**Automated Nuclei Counting and ET-1 Nuclear Quantification**

## Overview

This repository contains an image-analysis pipeline for processing fluorescence microscopy images of human microvascular epithelial cells (HMECs). The main goals of the project are:

- Automated **nuclei segmentation and counting** from DAPI images  
- **Quantification of nuclear ET-1 signal** under different experimental conditions  

The pipeline is designed to be reproducible, batch-based, and easy to run with minimal setup.

---

## Dataset

The dataset consists of fluorescence microscopy images stored as single-channel grayscale TIFF files. Each fluorescence channel is saved as a separate image, and channel identity is encoded in the file naming convention.

### Channel Encoding
- `_C0001`: Nuclear stain (used for segmentation and nuclei counting)
- `_C0002`: Phalloidin (used for cell morphology context)
- `_C0003`: Endothelin (ET-1 protein signal)

All images are analyzed directly as grayscale data; no color information is embedded in the files.

---

## Image Analysis Pipeline

Image processing is performed using **CellProfiler**, following a streamlined pipeline adapted from published workflows.

The pipeline includes:
- Channel assignment based on file names  
- Illumination correction to reduce background inhomogeneity  
- Automated nuclear segmentation from the DAPI channel  
- Mask generation for defining nuclear and cell-associated regions  
- Quantification of ET-1 fluorescence within nuclei and cells  

### Illumination Fraction

Nuclear localization of ET-1 is quantified using an illumination fraction:

E_frac = (ET-1 intensity in nucleus) / (ET-1 intensity in cell)

Values range from 0 (entirely non-nuclear) to 1 (entirely nuclear).

### Output and Downstream Analysis

CellProfiler exports all measurements as a **CSV file**, with one row per image. The CSV includes file metadata (file name, channel, stain, condition) along with object counts and intensity measurements.

The CSV is then processed using a **Python script** for aggregation and visualization. A **bar plot** is generated, and a two-sample **t-test** is performed to compare measurements between experimental groups. This step is currently performed manually.

---

## Setup

### Requirements
- **CellProfiler**
- **Python**
- Command-line access

### Running the Pipeline

After installing CellProfiler and downloading this repository, run the pipeline in headless mode:

```bash
CellProfiler.exe -c -r -p path/to/FullPipeline.cppipe \
                 -i path/to/input_data \
                 -o path/to/output_directory
```

**Command-line options:**
- `-c` : run CellProfiler without the graphical interface  
- `-r` : execute the pipeline  
- `-p` : specify the pipeline file  
- `-i` : specify the input image directory  
- `-o` : specify the output directory  

All measurements are exported as a CSV file to the output directory, which can be run in the python script.

---

## References

This pipeline was adapted from and informed by the following resources:

- BioImage Informatics Facility. (2020, July 2). *CellProfiler introduction* (A. Klemm, Presenter) [Video]. YouTube.  
  https://www.youtube.com/watch?v=QrzHQIiIDKM

- Hattori, A., Ohta, E., Nagai, M., Iwabuchi, K., & Okano, H. (2022). A new approach to analysis of intracellular proteins and subcellular localization using CellProfiler and ImageJ in combination. *Methods*, 203, 233–241.  
  https://doi.org/10.1016/j.ymeth.2021.04.019

- Yamashita, K., Discher, D. J., Hu, J., Bishopric, N. H., & Webster, K. A. (2001). Molecular regulation of the endothelin-1 gene by hypoxia. *The Journal of Biological Chemistry*, 276(16), 12645–12653.  
  https://doi.org/10.1074/jbc.M011344200

---

## Note:
This project was developed by a student and includes AI-assisted components. It is intended for educational and demonstrative purposes only and should not be cited as a primary research method.



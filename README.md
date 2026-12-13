# Image Enhancement in the Frequency Domain

A desktop application that applies frequency-domain and spatial-domain filters to grayscale images
and shows each result next to the original, so the same idea can be compared in both domains.

Course project for **Digital Image Processing** — Suez Canal University, Faculty of Computers and
Informatics.

![The application window](docs/gui.png)

---

## Contents

- [Documentation](#documentation)
- [What it does](#what-it-does)
- [Filters](#filters)
- [Comparison pairs](#comparison-pairs)
- [Getting started](#getting-started)
- [Running the application](#running-the-application)
- [Generating the comparison panels](#generating-the-comparison-panels)
- [Running the tests](#running-the-tests)
- [Project structure](#project-structure)
- [How it works](#how-it-works)
- [Results](#results)

---

## Documentation

- `report/` holds the project report and the presentation used for the practical exam.
- [`report/README.md`](/report/README.md) is the report itself, with the theory, the implementation of every filter and
  the discussion of the results.

---

## What it does

Load a grayscale image, choose one filter from a dropdown of eight, and see the result next to the
original. Every filter takes a 2-D grayscale `uint8` image and returns an image of the same size and
type, which is what both the interface and the comparison script rely on.

Four of the filters work in the frequency domain and four work in the spatial domain, so each
frequency result can be compared with the spatial filter that does the same job.

The interface is built with **PySide6** (Qt). Images are loaded, filtered and saved with **OpenCV**
and **NumPy**.

## Filters

| Filter | Domain | Function | Parameters | What it does |
| --- | --- | --- | --- | --- |
| Low-Pass | Frequency | `lowpass.lowpass` | `cutoff=30` | Keeps frequencies inside a circle of radius `cutoff`, so the image is smoothed and fine detail is removed. |
| High-Pass | Frequency | `highpass.highpass` | `cutoff=30` | Keeps everything outside the circle, so edges survive and flat areas become black. |
| Band-Pass | Frequency | `bandpass.bandpass` | `r_low=20, r_high=60` | Keeps a ring between two radii: medium detail stays, both the smooth background and the finest noise go. |
| Homomorphic | Frequency | `homomorphic.homomorphic` | `cutoff=30, gamma_low=0.5, gamma_high=2.0` | Works on the log of the image so illumination (low frequency) and reflectance (high frequency) can be scaled separately. Compresses dynamic range and lifts shadows. |
| Histogram Equalization | Spatial | `spatial.histogram_equalization` | none | Spreads the histogram over the full range, increasing global contrast. |
| Averaging | Spatial | `spatial.averaging` | `k=5` | Mean filter over a `k × k` window. The spatial counterpart of a low-pass filter. |
| Laplacian | Spatial | `spatial.laplacian` | none | Subtracts the Laplacian from the image, sharpening edges. The spatial counterpart of a high-pass filter. |
| Difference of Gaussians | Spatial | `spatial.dog` | `sigma1=1.0, sigma2=2.0` | Difference of two Gaussian blurs, a band-pass in the spatial domain. |

## Comparison pairs

`src/compare.py` runs each frequency filter next to the spatial filter that does the same job:

| Frequency | Spatial |
| --- | --- |
| Low-Pass | Averaging |
| High-Pass | Laplacian |
| Band-Pass | Difference of Gaussians |
| Homomorphic | Histogram Equalization |

The first three are the same operation in two domains: convolution in space is multiplication in
frequency. The fourth pair is not the same mathematics. Both aim at illumination and contrast, which
is what makes the pair worth looking at.

## Getting started

Python 3.10 or newer.

```bash
git clone https://github.com/3brady/Image-Enhancement-in-the-Frequency-Domain.git
cd Image-Enhancement-in-the-Frequency-Domain

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

python -m pip install -r requirements.txt
```

## Running the application

```bash
python main.py
```

Then: **Load image**, pick a filter from the dropdown, look at the result next to the original, and
**Save result** to write it into `results/`.

## Generating the comparison panels

```bash
python -m src.compare
```

This reads every image in `images/`, applies each pair from `methods.PAIRS`, and writes one
`original | frequency | spatial` panel per image and pair into `results/`. Run it as a module from
the repository root, because the script imports the package as `src.*`.

## Running the tests

```bash
python -m pytest
```

The tests cover the four frequency filters. For each one they check the mask itself, that a constant
image behaves as expected, and that a synthetic stripe pattern whose frequency falls inside or
outside the band is kept or removed. They need no image files and run in well under a second. The
same command runs in CI on every push and pull request.

## Project structure

```
.
├── main.py                     # entry point: builds the method registry and starts the GUI
├── pytest.ini                  # makes `src` importable when running pytest from the repo root
├── requirements.txt
├── docs/                       # screenshots used in this README
├── images/                     # sample inputs (noisy, low contrast, uneven lighting, sharp edges)
├── results/                    # generated comparison panels
├── report/                     # project report and presentation
├── src/
│   ├── core/
│   │   └── frequency.py        # DFT/IDFT, shift helpers, distance grid, apply_mask
│   ├── filters/
│   │   ├── lowpass.py
│   │   ├── highpass.py
│   │   ├── bandpass.py
│   │   ├── homomorphic.py
│   │   ├── spatial.py          # histogram equalization, averaging, Laplacian, DoG
│   │   └── methods.py          # METHODS registry and the PAIRS used for comparison
│   ├── gui/
│   │   └── gui.py              # PySide6 window: load, choose a filter, preview, save
│   └── compare.py              # runs every pair over images/ and writes panels into results/
└── tests/                      # pytest tests for the frequency filters
```

## How it works

`frequency.to_frequency` runs `cv2.dft` and shifts the zero frequency to the centre.
`frequency.distance_grid` builds `D(u, v)`, the distance of every point from that centre. Each
filter builds a mask over `D`, multiplies the spectrum by it, and `frequency.apply_mask` transforms
the result back to the spatial domain and clips it to `uint8`.

Because the interface passes only the image, every filter keeps its parameters as defaults. Change
a default in the module to change what the interface applies.

The masks used here are ideal (a hard 0/1 cut-off), which is the version covered in the lectures.
Ideal masks produce ringing near edges, and the report discusses it.

## Results

Each panel puts the original, the frequency-domain result and the spatial result side by side.

![Low-Pass compared with Averaging](results/edges_camera_Low-Pass_vs_Averaging.png)


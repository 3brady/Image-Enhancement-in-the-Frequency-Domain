# Image Enhancement in the Frequency Domain

> **Documents in this folder**
> - `README.md` — the report, with the theory, the implementation and the discussion.
> - `report.pdf` — the same report as a submitted PDF.
> - `slides.pdf` — the presentation used for the practical exam.

> Digital Image Processing (DIP) — Final Project Report

## 1. Introduction

Image enhancement aims to make useful image information easier to observe. This project implements four frequency-domain methods and four spatial-domain methods using Python, OpenCV and NumPy. It compares methods with similar objectives on four grayscale test images.

## 2. Objectives

- Understand the Discrete Fourier Transform (DFT) and its inverse (IDFT).
- Implement frequency masks for smoothing and detail extraction.
- Apply spatial filters directly to image pixels.
- Investigate contrast enhancement and uneven illumination correction.
- Compare the outputs visually using reproducible default parameters.

## 3. Theoretical Background

In the **spatial domain**, an image is represented by pixel intensities. In the **frequency domain**, it is represented by coefficients describing spatial variations in intensity. Low frequencies describe slowly varying content; high frequencies describe rapid changes, including edges and some noise.

The two-dimensional DFT of an image of height $M$ and width $N$ is:

$$
F(u,v)=\sum_{x=0}^{M-1}\sum_{y=0}^{N-1} f(x,y)e^{-j2\pi(ux/M+vy/N)}
$$

Its inverse reconstructs the image:

$$
f(x,y)=\frac{1}{MN}\sum_{u=0}^{M-1}\sum_{v=0}^{N-1} F(u,v)e^{j2\pi(ux/M+vy/N)}
$$

Frequency filtering multiplies the shifted spectrum by a mask $H$:

$$G(u,v)=H(u,v)F(u,v)$$

After shifting the zero frequency to the center, the radial distance used by the masks is:

$$D(u,v)=\sqrt{(u-\lfloor M/2\rfloor)^2+(v-\lfloor N/2\rfloor)^2}$$

## 4. System Architecture and Workflow

```mermaid
flowchart TD
    A[Grayscale input image] --> B{Selected method}
    B --> C[Frequency-domain filter]
    B --> D[Spatial-domain filter]
    C --> E[DFT and spectrum shift]
    E --> F[Frequency mask multiplication]
    F --> G[Inverse shift and IDFT]
    G --> H[Output image]
    D --> I[Direct pixel processing]
    I --> H
    H --> J[Display or save result]
```

The frequency branch illustrates the common process; homomorphic filtering additionally performs logarithmic and exponential transformations and percentile-based scaling.

| Component | Responsibility |
|---|---|
| [`main.py`](../main.py) | Application entry point |
| [`src/core/frequency.py`](../src/core/frequency.py) | Shared frequency transformations and masks application |
| [`src/filters/`](../src/filters/) | Eight enhancement methods |
| [`methods.py`](../src/filters/methods.py) | Method registry and comparison pairs |
| [`src/gui/`](../src/gui/) | Graphical interface module |
| [`compare.py`](../src/compare.py) | Side-by-side comparison generation |
| [`images/`](../images/) | Input images |
| [`results/`](../results/) | Saved outputs |
| [`tests/`](../tests/) | Test files |

## 5. Filter Implementation

### 5.1 Frequency-domain methods

#### Ideal Low-Pass Filter

Keeps frequencies within a cutoff radius and suppresses higher frequencies. It is useful for smoothing, although fine details may be lost.

$$H_{LP}(u,v)=\begin{cases}1&D(u,v)\leq D_0\\0&\text{otherwise}\end{cases}$$

```python
mask = np.zeros(shape, dtype=np.float32)
mask[distance <= cutoff] = 1
```

Default cutoff: **30**. [Source code](../src/filters/lowpass.py)

#### Ideal High-Pass Filter

Suppresses low frequencies and retains higher frequencies, highlighting rapid intensity changes.

$$H_{HP}(u,v)=\begin{cases}1&D(u,v)>D_0\\0&\text{otherwise}\end{cases}$$

```python
mask = np.zeros(shape, dtype=np.float32)
mask[distance > cutoff] = 1
```

Default cutoff: **30**. This implementation returns the filtered response rather than adding it to the original image. [Source code](../src/filters/highpass.py)

#### Ideal Band-Pass Filter

Retains frequencies between two radii, creating a ring-shaped mask.

$$H_{BP}(u,v)=\begin{cases}1&r_{low}\leq D(u,v)\leq r_{high}\\0&\text{otherwise}\end{cases}$$

```python
if r_low < 0 or r_high < r_low:
    raise ValueError("Invalid frequency range")
D = frequency.distance_grid(shape)
mask = (D >= r_low) & (D <= r_high)
return mask.astype(np.float32)
```

Default radii: **20 and 60**. The mask rejects the zero frequency when the lower radius is positive. [Source code](../src/filters/bandpass.py)

#### Homomorphic Filter

Treats slowly varying illumination and finer reflectance variations differently. The logarithm converts a multiplicative illumination model into an additive representation. The implemented filter applies two frequency gains, reconstructs the log-domain image, uses an exponential transformation, and rescales the output using the 0.5th and 99.5th percentiles.

```python
img = np.log1p(np.float32(gray))
F = frequency.to_frequency(img)
D = frequency.distance_grid(img.shape)
mask = np.where(D <= cutoff, gamma_low, gamma_high).astype(np.float32)
F = F * mask[:, :, np.newaxis]
```

Defaults: **cutoff = 30**, **gamma_low = 0.5**, **gamma_high = 2.0**. If the percentile range is degenerate, the original image is returned. [Source code](../src/filters/homomorphic.py)

### 5.2 Spatial-domain methods

All four functions operate directly on grayscale pixels without using the shared frequency module.

#### Histogram Equalization

Redistributes intensities using the cumulative histogram to improve global contrast. It does not necessarily increase brightness or correct local illumination differences.

```python
return cv2.equalizeHist(gray)
```

#### Averaging Filter

Replaces each pixel with the mean of its neighborhood. A larger kernel generally produces more smoothing.

$$g(x,y)=\frac{1}{k^2}\sum_{(i,j)\in W_k}f(x+i,y+j)$$

```python
return cv2.blur(gray, (k, k))
```

Default kernel: **5 × 5**.

#### Laplacian Sharpening

Uses the second spatial derivative to emphasize rapid intensity changes. Subtracting the Laplacian response from the original produces a sharpened image.

$$g=f-\nabla^2 f$$

```python
lap = cv2.Laplacian(gray, cv2.CV_64F)
sharp = gray.astype(np.float64) - lap
return np.clip(np.rint(sharp), 0, 255).astype(np.uint8)
```

Floating-point arithmetic preserves signed intermediate values. Rounding and clipping constrain the final output to valid 8-bit intensities.

#### Difference of Gaussians (DoG)

Subtracts two Gaussian-smoothed versions of an image, extracting a range of spatial scales. It acts as an approximate band-pass filter.

$$g=(G_{\sigma_1}*f)-(G_{\sigma_2}*f)$$

```python
g1 = cv2.GaussianBlur(np.float32(gray), (0, 0), sigma1)
g2 = cv2.GaussianBlur(np.float32(gray), (0, 0), sigma2)
diff = g1 - g2
```

Defaults: **sigma1 = 1.0**, **sigma2 = 2.0**. The implementation scales the difference to 0–255, rounds and clips it; a range smaller than `1e-6` returns an all-zero image.

[Spatial filters source code](../src/filters/spatial.py)

## 6. Experimental Setup

| Input image | Intended evaluation |
|---|---|
| `edges_camera.png` | Edges and fine details |
| `lowcontrast_moon.png` | Low contrast |
| `noisy_astronaut.png` | Noise and smoothing |
| `uneven_coins.png` | Uneven illumination |

| ![Camera](../images/edges_camera.png) | ![Moon](../images/lowcontrast_moon.png) | ![Astronaut](../images/noisy_astronaut.png) | ![Coins](../images/uneven_coins.png) |
|---|---|---|---|
| Camera | Moon | Astronaut | Coins |

The comparison script loads each image in grayscale, runs the paired methods using their default parameters, and saves three labeled panels: original, frequency-domain output and spatial-domain output.

The supplied results directory contains **32 individual filter outputs and 16 comparison images**, for a total of **48 PNG files**. The current comparison script generates the 16 paired images, not the individual outputs.

To reproduce the paired comparisons from the project root:

```bash
python -m src.compare
```

## 7. Experimental Results and Comparative Analysis

The figures below link to the existing project outputs. The discussion describes expected behavior based on the implementation; it does not claim measured quality scores or a universal winner.

### 7.1 Low-Pass vs Averaging

Both suppress fine variations. The ideal low-pass mask has an abrupt cutoff and can introduce ringing; averaging uses a local mean and can blur edges. The noisy astronaut image is particularly useful for inspecting noise suppression versus detail loss.

<details>
<summary>Edges Camera</summary>

![Low-Pass vs Averaging on edges_camera](../results/edges_camera_Low-Pass_vs_Averaging.png)

</details>

<details>
<summary>Lowcontrast Moon</summary>

![Low-Pass vs Averaging on lowcontrast_moon](../results/lowcontrast_moon_Low-Pass_vs_Averaging.png)

</details>

<details open>
<summary>Noisy Astronaut</summary>

![Low-Pass vs Averaging on noisy_astronaut](../results/noisy_astronaut_Low-Pass_vs_Averaging.png)

</details>

<details>
<summary>Uneven Coins</summary>

![Low-Pass vs Averaging on uneven_coins](../results/uneven_coins_Low-Pass_vs_Averaging.png)

</details>


### 7.2 High-Pass vs Laplacian

Both emphasize rapid intensity changes, but their outputs are not equivalent. High-pass returns isolated frequency content, whereas Laplacian subtracts its response from the original to produce a sharpened image. Inspect the camera image for edge visibility and the astronaut image for possible noise amplification.

<details open>
<summary>Edges Camera</summary>

![High-Pass vs Laplacian on edges_camera](../results/edges_camera_High-Pass_vs_Laplacian.png)

</details>

<details>
<summary>Lowcontrast Moon</summary>

![High-Pass vs Laplacian on lowcontrast_moon](../results/lowcontrast_moon_High-Pass_vs_Laplacian.png)

</details>

<details>
<summary>Noisy Astronaut</summary>

![High-Pass vs Laplacian on noisy_astronaut](../results/noisy_astronaut_High-Pass_vs_Laplacian.png)

</details>

<details>
<summary>Uneven Coins</summary>

![High-Pass vs Laplacian on uneven_coins](../results/uneven_coins_High-Pass_vs_Laplacian.png)

</details>


### 7.3 Band-Pass vs DoG

Both select a range of detail scales. Ideal band-pass has sharp radial boundaries, whereas DoG has a smoother frequency response. DoG also uses min-max normalization, so brightness differences between the displayed outputs do not directly measure filtering strength.

<details open>
<summary>Edges Camera</summary>

![Band-Pass vs DoG on edges_camera](../results/edges_camera_Band-Pass_vs_DoG.png)

</details>

<details>
<summary>Lowcontrast Moon</summary>

![Band-Pass vs DoG on lowcontrast_moon](../results/lowcontrast_moon_Band-Pass_vs_DoG.png)

</details>

<details>
<summary>Noisy Astronaut</summary>

![Band-Pass vs DoG on noisy_astronaut](../results/noisy_astronaut_Band-Pass_vs_DoG.png)

</details>

<details>
<summary>Uneven Coins</summary>

![Band-Pass vs DoG on uneven_coins](../results/uneven_coins_Band-Pass_vs_DoG.png)

</details>


### 7.4 Homomorphic vs Histogram Equalization

Both can improve visibility of details. Homomorphic filtering targets illumination and reflectance variations with different frequency gains, while histogram equalization adjusts global intensity distribution. The moon and coins images are useful for inspecting contrast and illumination respectively.

<details>
<summary>Edges Camera</summary>

![Homomorphic vs Histogram Equalization on edges_camera](../results/edges_camera_Homomorphic_vs_Histogram_Equalization.png)

</details>

<details>
<summary>Lowcontrast Moon</summary>

![Homomorphic vs Histogram Equalization on lowcontrast_moon](../results/lowcontrast_moon_Homomorphic_vs_Histogram_Equalization.png)

</details>

<details>
<summary>Noisy Astronaut</summary>

![Homomorphic vs Histogram Equalization on noisy_astronaut](../results/noisy_astronaut_Homomorphic_vs_Histogram_Equalization.png)

</details>

<details open>
<summary>Uneven Coins</summary>

![Homomorphic vs Histogram Equalization on uneven_coins](../results/uneven_coins_Homomorphic_vs_Histogram_Equalization.png)

</details>

## 8. Summary and Limitations

| Objective | Frequency method | Spatial method | Important trade-off |
|---|---|---|---|
| Smoothing | Low-Pass | Averaging | Noise suppression versus detail loss |
| Edge emphasis | High-Pass | Laplacian | Isolated response versus sharpening |
| Detail selection | Band-Pass | DoG | Abrupt versus smooth frequency selection |
| Contrast | Homomorphic | Histogram Equalization | Frequency-dependent gains versus global intensity mapping |

- Ideal frequency masks can introduce ringing around sharp edges.
- Averaging may blur useful details; sharpening may amplify noise.
- Results depend on image dimensions, cutoff radii, kernel size and Gaussian parameters.
- Clipping and normalization affect the visual appearance of the outputs.
- The comparison script performs visual comparison; it does not calculate PSNR, SSIM or execution time.
- Default parameters are not necessarily optimal or matched for equivalent filter strength.

## 9. Testing and Reproducibility

The earlier Band-Pass tests verified mask selection, output dimensions, the `uint8` output type, a constant input image, and rejection of a reversed frequency range. Those tests were reported to pass during development. The current full test suite has not been independently executed for this report.

Install dependencies and run the application from the repository root:

```bash
python -m pip install -r requirements.txt
python main.py
```

Run the test suite if pytest is installed:

```bash
python -m pytest
```

## 10. Conclusion

This project demonstrates two complementary approaches to image enhancement. Frequency-domain methods provide direct control over frequency components, while spatial-domain methods manipulate pixel neighborhoods or intensity distributions. Choosing a suitable filter depends on the image condition and the intended task. The saved side-by-side comparisons provide a practical basis for evaluating these trade-offs; quantitative quality assessment remains outside the implemented comparison workflow.

## 11. References

- [Project source code](../src/)
- [Project overview](../README.md)
- [OpenCV documentation](https://docs.opencv.org/4.x/)
- [NumPy documentation](https://numpy.org/doc/stable/)
- Gonzalez and Woods, *Digital Image Processing* (general theoretical reference).

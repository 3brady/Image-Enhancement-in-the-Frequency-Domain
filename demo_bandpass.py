import cv2
import matplotlib.pyplot as plt
from src.filters.bandpass import bandpass, ideal_bandpass_mask

gray = cv2.imread("images/test.jpg", cv2.IMREAD_GRAYSCALE)

if gray is None:
    raise FileNotFoundError("Image not found")

mask = ideal_bandpass_mask(gray.shape, 5, 30)
result = bandpass(gray, 5, 30)

plt.subplot(1, 3, 1)
plt.imshow(gray, cmap="gray")
plt.title("Original")
plt.axis("off")

plt.subplot(1, 3, 2)
plt.imshow(mask, cmap="gray")
plt.title("Mask")
plt.axis("off")

plt.subplot(1, 3, 3)
plt.imshow(result, cmap="gray")
plt.title("Band-Pass")
plt.axis("off")

plt.tight_layout()
plt.show()
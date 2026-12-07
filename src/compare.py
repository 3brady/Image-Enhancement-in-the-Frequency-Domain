import os
import cv2
import numpy as np

from src.filters import methods

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")


def run_comparisons(gray):

    results = {}

    for freq_name, spatial_name in methods.PAIRS:

        freq_result = methods.METHODS[freq_name](gray)
        spatial_result = methods.METHODS[spatial_name](gray)
        results[(freq_name, spatial_name)] = (freq_result, spatial_result)

    return results


def _labeled_panels(panels, labels):
    bar_height = 30
    width = panels[0].shape[1]
    columns = []
    for panel, label in zip(panels, labels):
        bar = np.full((bar_height, width), 255, dtype=np.uint8)
        cv2.putText(
            bar, label, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 0, 1, cv2.LINE_AA
        )
        columns.append(cv2.vconcat([bar, panel]))
    return cv2.hconcat(columns)


def save_all(images_dir="images", results_dir="results"):
    
    if not os.path.isabs(images_dir):
        images_dir = os.path.join(BASE_DIR, images_dir)
    if not os.path.isabs(results_dir):
        results_dir = os.path.join(BASE_DIR, results_dir)
    os.makedirs(results_dir, exist_ok=True)

    for filename in sorted(os.listdir(images_dir)):
        if not filename.lower().endswith(IMAGE_EXTENSIONS):
            continue
        gray = cv2.imread(os.path.join(images_dir, filename), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            print(f"Skipped (cannot read): {filename}")
            continue
        base = os.path.splitext(filename)[0]
        for (freq_name, spatial_name), (freq_result, spatial_result) in run_comparisons(gray).items():
            
            side_by_side = _labeled_panels(
                [gray, freq_result, spatial_result],
                ["Original", freq_name, spatial_name],
            )
            pair_name = f"{freq_name}_vs_{spatial_name}".replace(" ", "_")
            output_path = os.path.join(results_dir, f"{base}_{pair_name}.png")
            if cv2.imwrite(output_path, side_by_side):
                print(f"Saved: {output_path}")
            else:
                print(f"Skipped (cannot write): {output_path}")


if __name__ == "__main__":
    save_all()

"""Compare Cellpose built-in models on a cropped TIFF image.

The script loads a TIFF, takes the top-left third of its first two axes, runs
each configured Cellpose model on that crop, and displays the original crop
beside translucent mask overlays in a three-column Matplotlib figure. Masks
are kept in memory in a dictionary; this script does not save images or masks.

Configuration:
    file_path: TIFF file to analyze.
    model_type: Selects this script's processing branch. Only "cyto" is
        implemented; it does not select the pretrained Cellpose model.
    diameter: Optional expected cell diameter in pixels. With the current
        Cellpose API, None means no diameter-based rescaling, not automatic
        diameter estimation.

The built-in models compared are cpsam_v2, cpdino, cpdino-vitb, and cpsam.
The first use may download model weights. The two DINO models also require the
DINOv3 Python package to be installed in the active environment.

The crop is intended for a 2D image. For a ZYX stack, slicing the first two
axes crops Z and Y rather than Y and X, so the crop logic would need adjustment.
The "nuclei" branch is currently a placeholder and does not produce masks.

Future work: compare the masks against a ground-truth segmentation.
"""

import numpy as np
from cellpose import models, io
import tifffile
import matplotlib.pyplot as plt
from datetime import datetime

### PARAMETERS TO DEFINE ###

# TIFF image to analyze.
file_path = r'D:\image_analysis_projects\mubarak\BF_zstacks_image1_z3.tif'

# Selects this script's branch; currently only "cyto" is implemented.
model_type = 'cyto'  # or 'nuclei' depending on your data

# Optional expected cell diameter in pixels. None leaves the image unscaled.
diameter = None

## FUNCTIONS ###

def load_and_crop(file_path):
    """Load a TIFF and return a crop of its top-left third.

    Despite the function name, this does not resize the image: it crops the
    first two axes to one third of their original lengths.

    Args:
        file_path: Path to the TIFF image.

    Returns:
        A NumPy array containing the cropped image.

    Prints the original and cropped array shapes. The crop is spatially
    correct for a 2D image; for a ZYX stack, the first two axes are Z and Y.
    """
    image = tifffile.imread(file_path)

    height, width = image.shape[:2] 
    image_cut = image[:height//3, :width//3]

    print(f"Original image shape: {image.shape}")
    print(f"Cropped image shape: {image_cut.shape}")

    ''' ACTIVATE TO DISPLAY THE IMAGES
    # Display the images
    plt.figure(figsize=(10, 5))
    plt.subplot(1, 2, 1)
    plt.imshow(image, cmap='gray')
    plt.title('Original Image')
    plt.subplot(1, 2, 2)
    plt.imshow(image_cut, cmap='gray')
    plt.title('Resized Image')
    plt.show()
    '''
    return image_cut

def segment_image(image, model_type='cyto', diameter=None):
    """Run the configured built-in models and return their labelled masks.

    For ``model_type="cyto"``, this creates and evaluates cpsam_v2, cpdino,
    cpdino-vitb, and cpsam sequentially. Each model is requested on the GPU
    and evaluated with ``channels=[0, 0]`` for a grayscale image.

    Args:
        image: Image array to segment.
        model_type: Script branch to use. Only "cyto" is implemented; this
            value is not passed as the pretrained Cellpose model name.
        diameter: Optional cell diameter in pixels. None applies no
            diameter-based rescaling in the current Cellpose API.

    Returns:
        A dictionary mapping each pretrained model name to its labelled mask
        array. In each mask, zero denotes background and positive values label
        segmented objects.

    Note:
        The "nuclei" branch is unfinished and does not return a mask
        dictionary. The cpdino models require DINOv3 to be installed.
    """

    if model_type == 'cyto':
        print("Comparing the configured built-in Cellpose models.")

        list_of_models = ['cpsam_v2', 'cpdino', 'cpdino-vitb', 'cpsam']
        
        masks_dict = {}

        for model_name in list_of_models:

            print(f"[{datetime.now():%H:%M:%S}] Running model: {model_name}")

            # Initialize Cellpose model
            model_used = models.CellposeModel(gpu=True, 
                                         pretrained_model=model_name)

            # Run segmentation
            masks, _, _ = model_used.eval(image, 
                                     channels=[0, 0], 
                                     diameter=diameter)

            '''ACTIVATE TO DISPLAY THE INDIVIDUAL MASKS'
            plt.imshow(masks, cmap='nipy_spectral')
            plt.show()
            '''

            masks_dict[model_name] = masks
    
    elif model_type == 'nuclei':
        print('functionality for nuclei model is not implemented yet')
        # for the nucleus cpsam works both for cell contour and nuclei

    return masks_dict

def plot_masks(image, masks_dict):
    """Display the input image and all model masks in one figure.

    The figure uses three columns. The first panel shows the image; each
    remaining panel overlays one model's masks on the same image. Unused
    panels in the final row are hidden.

    Args:
        image: Cropped image used for segmentation.
        masks_dict: Mapping from model names to labelled mask arrays.

    Displays the figure with Matplotlib; it does not save it to disk.
    """
    num_plots = len(masks_dict) + 1
    num_columns = 3
    num_rows = (num_plots + num_columns - 1) // num_columns
    fig, axes = plt.subplots(
        num_rows,
        num_columns,
        figsize=(5 * num_columns+1, 5 * num_rows+1),
        squeeze=False,
    )
    axes = axes.ravel()

    axes[0].imshow(image, cmap='gray')
    axes[0].set_title('Original image')
    axes[0].axis('off')

    for ax, (model_name, masks) in zip(axes[1:], masks_dict.items()):
        ax.imshow(image, cmap='gray')
        ax.imshow(
            np.ma.masked_where(masks == 0, masks),
            cmap='nipy_spectral',
            alpha=0.5,
        )
        ax.set_title(f'{model_name} masks')
        ax.axis('off')

    for ax in axes[num_plots:]:
        ax.axis('off')

    plt.tight_layout()
    plt.show()


### MAIN ###
def main():
    """Load the configured image, segment it, and display the comparison."""
    image= load_and_crop(file_path)
    masks_dict = segment_image(image, model_type=model_type, diameter=diameter)
    plot_masks(image, masks_dict)


if __name__ == "__main__":
    main()


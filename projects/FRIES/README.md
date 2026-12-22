# FRIES: FRC and FWHM Resolution Imaging Estimation Suite

This suite contains workflows for estimating image resolution in data acquired with Airyscan or matrix detectors, including STED microscopy.

## FRC: Fourier Ring Correlation workflow

The FRC workflow uses the [BIOP Fiji plugin for Fourier Ring Correlation](https://imagej.net/plugins/fourier-ring-correlation).

### Running the macro

**Input:** An Airyscan `.czi` image containing two acquisitions of the same XY area. The two channels should use identical excitation and emission parameters. The image may also contain multiple Z-steps or time points.

In Fiji, open **Macros > Startup Macros**, load `FRC_calculations_from_duplicate_image.ijm`, and click **Run**.

![Image_01](resources/fiji_01.png)

In the dialog, select the channels and Z-slice for the FRC calculation, and choose the resolution criterion.

**Output:** Save the plot data manually along with the `.csv` Fiji results table.

## FWHM: Full Width at Half Maximum workflow

### Outer mitochondrial membrane

Use this workflow to calculate FWHM resolution from images of the outer mitochondrial membrane.

### Microtubules

Use this workflow to calculate FWHM resolution from images of microtubules.

**Input:** Single Z-stack images.

### Running the workflow

The workflow consists of a Fiji Groovy script for extracting intensity profiles and a Python script for Gaussian fitting and plotting.

#### Fiji script

In Fiji, open **Macros > Startup Macros**, load `microtubules_profiles20261220.groovy`, and click **Run**.

**Parameters:** Configure the following parameters in the script:

1. Width of the line used to quantify intensity.
2. Output directory for the `.csv` files.
3. Suffix added to the output filename. The filename contains the ROI ID followed by this suffix.

In Fiji, draw line ROIs along the microtubules and add them to the ROI Manager.

**Output:** `.csv` files containing intensity measurements perpendicular to each line ROI.

#### Python code

Open `py09_gaussian_fit_and_plotting.py` in a Python code editor.

**Parameters:** Configure the following parameters in the script:

1. Folder containing the `.csv` files to compare.
2. FWHM factor.
3. Pixel size, to convert pixels to nanometres.
4. Suffixes identifying the files to compare in the same plot.

**Output:** A `Plots` folder containing an individual XY graph for each ROI and a combined plot with a histogram of the FWHM-value distribution.

![Image_02](resources/graphs_02.png)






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

```mermaid
flowchart TD
    A[("Input<br/>Single Z-stack images")] --> B{{"Fiji (ImageJ)"}}

    subgraph FIJI["Step 1 — Fiji / Groovy"]
        B --> C["Macros &gt; Startup Macros<br/>load <code>microtubules_profiles20261220.groovy</code>"]
        C --> D["Set parameters:<br/>• line width<br/>• output directory<br/>• filename suffix"]
        D --> E["Draw line ROIs along microtubules<br/>→ add to ROI Manager"]
        E --> F["Run script"]
    end

    F --> G[/"Output: .csv files<br/>intensity profiles ⟂ to each line ROI"/]

    subgraph PY["Step 2 — Python"]
        G --> H["Open <code>py09_gaussian_fit_and_plotting.py</code>"]
        H --> I["Set parameters:<br/>• .csv folder<br/>• FWHM factor<br/>• pixel size (px → nm)<br/>• suffixes to compare"]
        I --> J["Gaussian fit → FWHM"]
    end

    J --> K[/"Output: <code>Plots/</code> folder"/]
    K --> L["Individual XY graph per ROI"]
    K --> M["Combined plot + histogram<br/>of FWHM distribution"]

    classDef io fill:#eef7ff,stroke:#3b82f6,color:#0b3b66;
    classDef out fill:#f0fdf4,stroke:#22c55e,color:#14532d;
    class A io;
    class G,K,L,M out;
```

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






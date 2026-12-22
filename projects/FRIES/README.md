# FRIES: FRC and FWHM Resolution Imaging Estimation Suite

List of analysis workflows developed for Resolution Estimation of Images coming from Airyscan or matrix detectors + STED microscopy.

## FRC: Workflow for FRC calculation usign the BIOP Fiji Plugin 
Plugin info: https://imagej.net/plugins/fourier-ring-correlation

### Macro to run the plugin
*Input image:* Airyscan .czi image containing a double acquisition on the same xy area, using two channels which acquire exactly the same ex/em parameters. The image can also contain several Z-steps and/or time-frames.

On Fiji>Macros>Startup Macros... open the FRC_calculations_from_duplicate_image.ijm. Click Run.

![Image_01](resources/fiji_01.png.png)

A menu will appear, select there the channels to calculate the FRC, and also the Z. Select the resolution criterion.

*Output:* Save manually the data from the plots and the .csv Fiji results table.

## FWHM: Workflow for FWHM calculation from images of outer mitochondrial membrane 

## FWHM: Workflow for FWHM calculation from images of microtubules



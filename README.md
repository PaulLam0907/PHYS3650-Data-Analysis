# PHYS3650-Data-Analysis
A data analysis assignment for PHYS3650 Observational Astronomy. This project aims to produce a higher signal-to-noise ratio RGB image from the given data found [here](https://drive.google.com/drive/folders/135W49XAY5TrDIjFytI-CgNKg2p1MBGcn).

The target object is chosen to be The Ring Nebula M57.

8 December 2025  
Lam Siu Ping  

## Table of Contents
- [Tools](#tools)
- [Methodology](#methodology)
- [Directory Structure](#directory-structure)


## Tools
Programming language : Python

Python Packages : astropy, ccdproc, numpy, matplotlib  


## Methodology
1. Produce master bias frame

Collect all raw bias frames from the given dataset

Combine using `ccdproc.combine()` with `method=”average”` as the stacking method. 
Mean value is used instead of median because of the insufficient sample size, taking mean value could better eliminate “outlier” in data.

Save and output the resultant data into .fits file


2. Produce master dark frame

Collect all raw dark frames from the given dataset

Subtract master bias from each dark frame using `ccdproc.subtract_bias()`

Combine the calibrated dark frames using `ccdproc.combine()` with the stacking method set to average.

Save and output the resultant data into .fits file

Note that it is suspected that a data corruption in the exposure time of dark files has occurred. Accordingly, the exposure time of dark files is manually modified to 30 seconds (previously assumed to be 0.1 second).


3. Produce master flat field frame

Collect all raw flat field frames of the same color channel from the given dataset

Subtract master bias and master dark (`ccdproc.subtract_dark()`) from each flat field frame. Note that master dark is scaled to the factor of (`exposure time of flat / exposure time of dark`) before subtraction.

Normalize the calibrated flats by dividing its mean value

Combine the calibrated flat field frames with stacking method as average

Save and output the resultant data into .fits file


4. Calibrate light frame for each color channe

Note that there have only one light frame given for each color channel

Scale the master dark frame to the factor of (`exposure time of light frame / exposure time of dark frame`)

Subtract master bias and scaled master dark from light frame

Divide the resultant light frame by master flat field frame using `ccdproc.flat_correct()`

Save and output the resultant data into .fits file


5. produce required RGB image

Combine the calibrated light frame in different color channels using `astropy.visualization.make_lupton_rgb()`. 

Set `stretch = 500` and `Q = 8`.


## Directory Structure
```
Root
|
|-- bias.py
|-- dark.py
|-- flat.py
|-- calibrate.py
|-- main.py
|-- output
|-- data
|        |-- M57_R_30s.fits
|        |-- M57_G_30s.fits
|        |-- M57_B_30s.fits
|        |-- M57_Ha_30s.fits
|        |-- bias_frame
|        |        |-- ...
|        |
|        |-- dark_frame
|        |        |-- ...
|        |
|        |-- flatfield_frame
|        |        |-- red
|        |        |        |-- ...
|        |        |
|        |        |-- green
|        |        |        |-- ...
|        |        |
|        |        |-- blue
|        |        |        |-- ...
|        |        |
|        |        |-- Ha
|        |        |        |-- ...
|
```


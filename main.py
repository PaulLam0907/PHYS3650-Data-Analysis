"""
Make RGB Image for M57 from Data Provided

To create proper image of the target, we need :
1.) Flat field frame : correct for different responses of individual pixels
2.) Dark frame       : remove dark current
3.) Bias frame       : remove bias counts

Procedure to create RGB image :
1.) Combine Bias Frame --> Master Bias
2.) Combining ( Individual Dark Frame - Master Bias ) --> Master Dark
3.) Combining ( Individual Flat Frame - Master Bias - Master Dark (scaled) ) --> Master Flat
4.) ( Each Color Channel - Master Bias - Master Dark ) / ( Master flat )
5.) Make RGB Image

??? Raw flat field - dark
??? ( Raw image - dark ) / ( master flat )

(Raw image - bias - dark) / flat
"""


# import numpy as np
# from astropy.io import fits  # read .fits file
from astropy.visualization import make_lupton_rgb  # for making RGB image
from astropy.nddata import CCDData
import matplotlib.pyplot as plt  # for plotting graph

from bias import make_master_bias
from dark import make_master_dark
from flat import make_master_flat
from calibrate import calibrate_color_channel

########## Path to Source and Output ##########
src = {
    "bias": "data/bias_frame/",
    "dark": "data/dark_frame/",
    "flat_field": {
        "red": "data/flatfield_frame/red/",
        "green": "data/flatfield_frame/green/",
        "blue": "data/flatfield_frame/blue/",
        "Ha": "data/flatfield_frame/Ha/"
    },
    "red": "data/M57_R_30s.fits",
    "green": "data/M57_G_30s.fits",
    "blue": "data/M57_B_30s.fits",
    "Ha": "data/M57_Ha_30s.fits"
}

output = {
    "master_bias": "output/master_bias.fits",
    "master_dark": "output/master_dark.fits",
    "master_flat_red": "output/master_flat_red.fits",
    "master_flat_green": "output/master_flat_green.fits",
    "master_flat_blue": "output/master_flat_blue.fits",
    "master_flat_Ha": "output/master_flat_Ha.fits",
    "red_calibrated": "output/M57_R_calibrated.fits",
    "green_calibrated": "output/M57_G_calibrated.fits",
    "blue_calibrated": "output/M57_B_calibrated.fits",
    "Ha_calibrated": "output/M57_Ha_calibrated.fits",
}
###############################################

# 1.) Combine Bias Frame --> Master Bias
"""
# get bias frame
bias_frames = ["data/bias_frame/" + i for i in os.listdir("data/bias_frame")]

# combine bias frames
master_bias = ccdp.combine(
        bias_frames,
        method = "median",  # take median of the data
        unit = "adu",
        sigma_clip = True
)

# output combined bias
master_bias.write("output/master_bias.fits", overwrite = True)
"""
# master_bias = make_master_bias(src["bias"], output["master_bias"])
master_bias = CCDData.read(output["master_bias"], unit = "adu")

# plot master bias
# plt.imshow(np.log(fits.open("output/master_bias.fits")[0].data), cmap = "gray")
# plt.imshow(CCDData.read("output/master_bias.fits", unit = "adu").data, cmap = "gray")
# plt.show()

# 2.) Combining ( Individual Dark Frame - Master Bias ) --> Master Dark
"""
# get dark frame
dark_frames = ["data/dark_frame/" + i for i in os.listdir("data/dark_frame")]
dark_frames_calibrated = []  # = individual dark - master bias

# calibrate dark frames
for dark_file in dark_frames:
    dark = CCDData.read(dark_file, unit = "adu")  # read dark frame
    dark_calibrated = ccdp.subtract_bias(dark, master_bias)  # individual dark - master bias
    dark_frames_calibrated.append(dark_calibrated)  # append to list
    
# combine dark frames
master_dark = ccdp.combine(
        dark_frames_calibrated,
        method = "median",  # take median of the data
        unit = "adu",
        sigma_clip = True
)

# normalize by exposure time for scaling later
# master_dark.data /= master_dark.header["exptime"]

# output combined calibrated dark
master_dark.write("output/master_dark.fits", overwrite = True)
"""
# master_dark = make_master_dark(src["dark"], output["master_dark"], output["master_bias"])
master_dark = CCDData.read(output["master_dark"], unit = "adu")

# plot master dark
# plt.imshow(np.log(fits.open("output/master_dark.fits")[0].data), cmap = "gray")
# plt.imshow(CCDData.read("output/master_dark.fits", unit = "adu").data, cmap = "gray")
# plt.show()

# 3.) Combining ( Individual Flat Frame - Master Bias - Master Dark (scaled) ) --> Master Flat
"""
# get flat field frame
flat_field_frames = ["data/flatfield_frame/" + i for i in os.listdir("data/flatfield_frame")]
flat_field_frames_calibrated = []  # = individual flat - master bias - scaled master dark

# calibrate flat field frames
for flat_file in flat_field_frames:
    flat = CCDData.read(flat_file, unit = "adu")  # read flat field frame
    flat_no_bias = ccdp.subtract_bias(flat, master_bias)  # individual flat - master bias
    flat_calibrated = ccdp.subtract_dark(flat_no_bias, master_dark)  # result - master dark
    flat_calibrated /= np.median(flat_calibrated.data)  # normalize flat by median value
    flat_field_frames_calibrated.append(flat_calibrated)  # append to list
    
# combine flat field frames
master_flat = ccdp.combine(
        flat_field_frames_calibrated,
        method = "median",  # take median of the data
        unit = "adu",
        sigma_clip = True
)

# output combined calibrated flat
master_flat.write("output/master_flat.fits", overwrite = True)
"""
# master_flat_red = make_master_flat(src["flat_field"]["red"], output["master_flat_red"], output["master_bias"], output["master_dark"])
# master_flat_green = make_master_flat(src["flat_field"]["green"], output["master_flat_green"], output["master_bias"], output["master_dark"])
# master_flat_blue = make_master_flat(src["flat_field"]["blue"], output["master_flat_blue"], output["master_bias"], output["master_dark"])
# master_flat_Ha = make_master_flat(src["flat_field"]["Ha"], output["master_flat_Ha"], output["master_bias"], output["master_dark"])
master_flat_red = CCDData.read(output["master_flat_red"], unit = "adu")
master_flat_green = CCDData.read(output["master_flat_green"], unit = "adu")
master_flat_blue = CCDData.read(output["master_flat_blue"], unit = "adu")
master_flat_Ha = CCDData.read(output["master_flat_Ha"], unit = "adu")

# plot master flat
# for i in [master_flat_red, master_flat_green, master_flat_blue, master_flat_Ha]:
#     plt.imshow(i.data)
#     plt.show()

# 4.) ( Each Color Channel - Master Bias - Master Dark ) / ( Master flat )
# get color image in each channel
# red = CCDData.read("data/M57_R_30s.fits", unit = "adu")
# green = CCDData.read("data/M57_G_30s.fits", unit = "adu")
# blue = CCDData.read("data/M57_B_30s.fits", unit = "adu")
# Ha = CCDData.read("data/M57_Ha_30s.fits", unit = "adu")
"""
[ METADATA For Red M57_R_30s.fits ]
SIMPLE  =                    T
BITPIX  =                   16 /8 unsigned int, 16 & 32 int, -32 & -64 real
NAXIS   =                    2 /number of axes
NAXIS1  =                 4656 /fastest changing axis
NAXIS2  =                 3520 /next to fastest changing axis
BSCALE  =                    1 / physical = BZERO + BSCALE*array_value
BZERO   =                32768 / physical = BZERO + BSCALE*array_value
DATE-OBS= '2024-11-07T10:59:12' /YYYY-MM-DDThh:mm:ss observation start, UT
EXPTIME =   30.000000000000000 /Exposure time in seconds
EXPOSURE=   30.000000000000000 /Exposure time in seconds
SET-TEMP=  -20.000000000000000 /CCD temperature setpoint in C
CCD-TEMP=  -16.500000000000000 /CCD temperature at start of exposure in C
XPIXSZ  =   3.7999999999999998 /Pixel Width in microns (after binning)
YPIXSZ  =   3.7999999999999998 /Pixel Height in microns (after binning)
XBINNING=                    1 /Binning factor in width
YBINNING=                    1 /Binning factor in height
XORGSUBF=                    0 /Subframe X position in binned pixels
YORGSUBF=                    0 /Subframe Y position in binned pixels
READOUTM= 'Mode0   ' /          Readout mode of image
FILTER  = 'R       ' /          Filter used when taking image
IMAGETYP= 'Light Frame' /       Type of image
FOCALLEN=   3400.0000000000000 /Focal length of telescope in mm
APTDIA  =   406.00000000000000 /Aperture diameter of telescope in mm
APTAREA =   129461.89526438713 /Aperture area of telescope in mm^2
EGAIN   =   1.0011097192764282 /Electronic gain in e-/ADU
SBSTDVER= 'SBFITSEXT Version 1.0' /Version of SBFITSEXT standard in effect
SWCREATE= 'MaxIm DL Version 6.20 191204 32X0M' /Name of software
SWSERIAL= '32X0M-KRA8F-60T8Q-UWMX8-S6WM8-TQ' /Software serial number
OBJCTRA = '18 53 37' /          Nominal Right Ascension of center of image
OBJCTDEC= '+33 01 47' /         Nominal Declination of center of image
OBJCTALT= ' 51.0794' /          Nominal altitude of center of image
OBJCTAZ = '295.5276' /          Nominal azimuth of center of image
OBJCTHA = '  2.8377' /          Nominal hour angle of center of image
SITELAT = '22 17 04' /          Latitude of the imaging location
SITELONG= '114 08 15' /         Longitude of the imaging location
JD      =   2460621.9577777777 /Julian Date at start of exposure
JD-HELIO=   2460621.9565772838 /Heliocentric Julian Date at exposure midpoint
AIRMASS =   1.2822050671784342 /Relative optical path length through atmosphere
OBJECT  = '        '
TELESCOP= '        ' /          telescope used to acquire this image
INSTRUME= 'ASI Camera (1)'
OBSERVER= '        '
NOTES   = '        '
FLIPSTAT= '        '
CSTRETCH= 'Medium  ' /          Initial display stretch mode
CBLACK  =                 1999 /Initial display black level in ADUs
CWHITE  =                 2540 /Initial display white level in ADUs
PEDESTAL=                    0 /Correction to add for zero-based ADU
SWOWNER = 'The University of Hong Kong' /Licensed owner of software
END
"""

# plot un-calibrated color channel
# for i in [red, green, blue, Ha]:
#     plt.imshow(np.log(i.data))
#     plt.show()

"""
# function for calibrating each color channel
def calibrate_color_channel(_frame, _master_bias, _master_dark, _master_flat):
    # result = ccdp.subtract_bias(_frame, _master_bias)  # image - master bias
    result = ccdp.subtract_dark(  # result - master dark
            _frame,
            _master_dark,
            exposure_time = "exptime",
            exposure_unit = u.second,
            # scale = True  # scale dark frame by exposure time
    )
    result = ccdp.flat_correct(result, _master_flat)  # result / master flat
    # result = ccdp.ccd_process(
    #         _frame,
    #         dark_frame = _master_dark,
    #         master_flat = _master_flat,
    #         # dark_scale = True,  # enable dark scaling based on exposure time header
    #         exposure_key = "exptime",
    #         exposure_unit = u.second
    #         # gain = 1.0
    # )
    
    return result
"""

# calibrate each color channel
# red_calibrated = calibrate_color_channel(src["red"], output["red_calibrated"], output["master_bias"], output["master_dark"], output["master_flat_red"])
# green_calibrated = calibrate_color_channel(src["green"], output["green_calibrated"], output["master_bias"], output["master_dark"], output["master_flat_green"])
# blue_calibrated = calibrate_color_channel(src["blue"], output["blue_calibrated"], output["master_bias"], output["master_dark"], output["master_flat_blue"])
# Ha_calibrated = calibrate_color_channel(src["Ha"], output["Ha_calibrated"], output["master_bias"], output["master_dark"], output["master_flat_Ha"])
red_calibrated = CCDData.read(output["red_calibrated"], unit = "adu")
green_calibrated = CCDData.read(output["green_calibrated"], unit = "adu")
blue_calibrated = CCDData.read(output["blue_calibrated"], unit = "adu")
Ha_calibrated = CCDData.read(output["Ha_calibrated"], unit = "adu")

# plot calibrated color channel
# for i in [red_calibrated, green_calibrated, blue_calibrated, Ha_calibrated]:
#     plt.imshow(np.log(i.data))
#     plt.show()

# 5.) Make RGB Image
rgb_calibrated = make_lupton_rgb(
        red_calibrated,
        green_calibrated,
        blue_calibrated,
        Ha_calibrated,
        stretch = 500,  # stretch < Q
        Q = 8  # ( Q / stretch ) large = darker
)
# stretch = 5 : brightness ; Q = 8 : contrast

# show the final image
plt.imshow(rgb_calibrated)  # origin = "lower"
plt.show()

"""
# Read .fits file
r = fits.open("data\M57_R_30s.fits")
g = fits.open("data\M57_G_30s.fits")
b = fits.open("data\M57_B_30s.fits")

# Read image data ( primary HDU )
r_data = r[0].data
g_data = g[0].data
b_data = b[0].data

# show the data
# plt.imshow(np.log(r_data))
# plt.show()
# plt.imshow(r_data)
# plt.show()

# Make RGB image
# rgb = make_lupton_rgb(r_data, g_data, b_data)
"""

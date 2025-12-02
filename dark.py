"""
Module to make Master Dark Frame

// thermal noise , dark current

Exposure time = 0
"""

import os
from astropy.nddata import CCDData
import ccdproc as ccdp


def make_master_dark(dir_, output_fname, master_bias_fname):
    """
    Combining ( Individual Dark Frame - Master Bias ) --> Master Dark
    
    :param dir_: directory containing all dark frames
    :param output_fname: the file name of outputted master bias. specify parent path if needed.
    :param master_bias_fname: file name of master bias frame. specify path if not at root folder
    :return: astropy.nddata.ccddata.CCDData
    """
    # get dark frame
    dark_frames = [dir_ + i for i in os.listdir(dir_)]
    dark_frames_calibrated = []  # = individual dark - master bias
    
    # read master bias frame
    master_bias = CCDData.read(master_bias_fname, unit = "adu")
    
    # calibrate dark frames
    for dark_file in dark_frames:
        dark = CCDData.read(dark_file, unit = "adu")  # read dark frame
        dark_calibrated = ccdp.subtract_bias(dark, master_bias)  # individual dark - master bias
        dark_frames_calibrated.append(dark_calibrated)  # append to list
    
    # combine dark frames
    master_dark = ccdp.combine(
            dark_frames_calibrated,
            method = "average",  # take median of the data
            unit = "adu",
            sigma_clip = True
    )
    
    # normalize by exposure time for scaling later
    # master_dark.data /= master_dark.header["exptime"]
    
    # output combined calibrated dark
    master_dark.write(output_fname, overwrite = True)
    
    return master_dark

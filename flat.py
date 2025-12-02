"""
Module to make Master Flat Field Frame

// sensor dust artifacts

Flat Exposure Time (according to file name) :
    red = 1.5
    green = 1, 1, 1.5
    blue = 1
    Ha = 20, 25, 35
    
Light Frame Exposure Time (metadata) :
    red = 30s
    green = 30s
    blue = 30s
    Ha = 60s
"""

import os
import numpy as np
from astropy.nddata import CCDData
from astropy import units as u
import ccdproc as ccdp

def make_master_flat(dir_, output_fname, master_bias_fname, master_dark_fname):
    """
    Combining ( Individual Flat Frame - Master Bias - Master Dark (scaled) ) --> Master Flat
    
    :param dir_: directory containing all flat frames ( in the same color filter )
    :param output_fname: the file name of outputted master bias. specify parent path if needed.
    :param master_bias_fname: file name of master bias frame. specify path if not at root folder
    :param master_dark_fname: file name of master dark frame. specify path if not at root folder
    :return: astropy.nddata.ccddata.CCDData
    """
    # get flat field frame
    flat_field_frames = [dir_ + i for i in os.listdir(dir_)]
    flat_field_frames_calibrated = []  # = individual flat - master bias - scaled master dark
    
    # read master bias frame
    master_bias = CCDData.read(master_bias_fname, unit = "adu")
    master_dark = CCDData.read(master_dark_fname, unit = "adu")
    
    # calibrate flat field frames
    for flat_file in flat_field_frames:
        flat = CCDData.read(flat_file, unit = "adu")  # read flat field frame
        flat = ccdp.subtract_bias(flat, master_bias)  # individual flat - master bias
        
        # scale dark frame = (dark - bias) * ( flat frame exposure time ) / ( dark frame exposure time )
        flat_exptime = flat.meta["exptime"]  # exposure time for individual flat field frame
        master_dark_exptime = 0.1  # ASSUME exposure time for dark frame
        master_dark_scaled = master_dark * np.ones(master_dark.shape) * flat_exptime / master_dark_exptime  # scale dark frame
        master_dark_scaled = CCDData(master_dark_scaled, unit = master_dark.unit, meta = master_dark.meta)  # convert object to supported type
        
        flat_calibrated = ccdp.subtract_dark(  # result - master dark (scaled)
                flat,
                master_dark_scaled,
                exposure_time = "exptime",
                exposure_unit = u.second,
                # scale = True  # scale dark frame by exposure time
        )
        
        # normalize flat by mean value
        flat_normalized = flat_calibrated / np.mean(flat_calibrated.data)
        flat_calibrated = CCDData(flat_normalized, unit = flat_calibrated.unit, meta = flat_calibrated.meta)  # convert object to supported type
        
        flat_field_frames_calibrated.append(flat_calibrated)  # append to list
    
    # combine flat field frames
    master_flat = ccdp.combine(
            flat_field_frames_calibrated,
            method = "average",  # take mean of the data
            unit = "adu",
            sigma_clip = True
    )
    # master_flat = ccdp.Combiner(flat_field_frames_calibrated).median_combine()
    
    # normalize flat by median value
    # master_flat_normalized = master_flat / np.median(master_flat.data)
    # master_flat = CCDData(master_flat_normalized, unit = master_flat.unit, meta = master_flat.meta)  # convert object to supported type
    
    # output combined calibrated flat
    master_flat.write(output_fname, overwrite = True)
    
    return master_flat

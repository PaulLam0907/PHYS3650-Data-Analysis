"""
Module to Calibrate Image By Master Dark and Master Flat Field Frame
"""
import numpy as np
from astropy.nddata import CCDData
from astropy import units as u
import ccdproc as ccdp

def calibrate_color_channel(frame_fname, output_fname, master_bias_fname, master_dark_fname, master_flat_fname):
    """
    Function for calibrating each color channel
    ( Each Color Channel - Master Bias - Master Dark ) / ( Master flat )
    
    :param frame_fname: file name of light frame. specify path if not at root folder
    :param output_fname: the file name of outputted light frame. specify parent path if needed.
    :param master_bias_fname: file name of master bias frame. specify path if not at root folder
    :param master_dark_fname: file name of master dark frame. specify path if not at root folder
    :param master_flat_fname: file name of master flat frame. specify path if not at root folder
    :return: astropy.nddata.ccddata.CCDData
    """
    frame = CCDData.read(frame_fname, unit = "adu")
    master_bias = CCDData.read(master_bias_fname, unit = "adu")
    master_dark = CCDData.read(master_dark_fname, unit = "adu")
    master_flat = CCDData.read(master_flat_fname, unit = "adu")
    
    # scale dark frame = (dark - bias) * ( light frame exposure time ) / ( dark frame exposure time )
    frame_exptime = frame.meta["exptime"]  # exposure time for light frame
    master_dark_exptime = 0.1  # ASSUME exposure time for dark frame
    master_dark_scaled = master_dark * np.ones(master_dark.shape) * frame_exptime / master_dark_exptime  # scale dark frame
    master_dark_scaled = CCDData(master_dark_scaled, unit = master_dark.unit, meta = master_dark.meta)  # convert object to supported type
    
    # calibrate light frame
    result = ccdp.subtract_bias(frame, master_bias)  # image - master bias
    result = ccdp.subtract_dark(  # result - master dark (scaled)
            result,
            master_dark_scaled,
            exposure_time = "exptime",
            exposure_unit = u.second,
            # scale = True  # scale dark frame by exposure time
    )
    result = ccdp.flat_correct(result, master_flat)  # result / master flat
    
    # result = ccdp.ccd_process(
    #         frame,
    #         dark_frame = master_dark,
    #         master_flat = master_flat,
    #         # dark_scale = True,  # enable dark scaling based on exposure time header
    #         exposure_key = "exptime",
    #         exposure_unit = u.second
    #         # gain = 1.0
    # )
    
    # output calibrated light frame
    result.write(output_fname, overwrite = True)
    
    return result

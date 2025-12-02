"""
Module to make Master Bias Frame

// inherent sensor / read noise

Exposure time = 0.01
"""

import os
import ccdproc as ccdp

def make_master_bias(dir_, output_fname):
    """
    Combine Bias Frame --> Master Bias
    
    :param dir_: directory containing all bias frames
    :param output_fname: the file name of outputted master bias. specify parent path if needed.
    :return: astropy.nddata.ccddata.CCDData
    """
    # get bias frame
    bias_frames = [dir_ + i for i in os.listdir(dir_)]
    
    # combine bias frames
    master_bias = ccdp.combine(
            bias_frames,
            method = "average",  # take median of the data
            unit = "adu",
            sigma_clip = True
    )
    
    # output combined bias
    master_bias.write(output_fname, overwrite = True)
    
    return master_bias

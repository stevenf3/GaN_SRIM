import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from srim import TRIM, Ion, Layer, Target
from srim.output import Results
from icecream import ic
from SRIM_to_csv import *

energy_list = [1.75e6]
fluence = 3e11  # ions/cm^2

Al_concentration = 0.1

for num_ions in [100, 1000, 10000, 100000]:
    for energy in energy_list:
        ion = Ion('O', energy=energy)

        GaN = Layer({
            'Ga': {
                'stoich': 1,
                'E_d':28
            },
            'N': {
                'stoich': 1,
                'E_d':12
            }
        }, density=6.15, width=20000)

        AlN = Layer({
            'Al': {
                'stoich': 1,
                'E_d':40
            },
            'N': {
                'stoich': 1,
                'E_d':18
            }
        }, density=3.26, width=10000)

        AlGaN = Layer({
            'Ga': {
                'stoich': 1 - Al_concentration,
                'E_d':25
            },
            'Al': {
                'stoich': Al_concentration,
                'E_d':28
            },
            'N': {
                'stoich': 1,
                'E_d':14
            }
        }, density=5.32, width=10000)

        Alumina = Layer({
            'Al': {
                'stoich': 2,
                'E_d':18
            },
            'O': {
                'stoich': 3,
                'E_d':76
            }
        }, density=3.99, width=100000)

        target = Target([GaN, AlN])

        trim = TRIM(target, ion, number_ions=num_ions, angle_ions=0, calculation=1)

        #srim_exe = "C:\\Users\\steve\\Downloads\\SRIM-2013"
        srim_exe = './SRIM-2013'
        results = trim.run(srim_exe)

        newpath = f'./GaN/{energy/1e6}MeV_Au_GaN_{num_ions/1000}k_ions/'
        if not os.path.exists(newpath):
            os.makedirs(newpath)

        TRIM.copy_output_files(srim_exe, newpath)

        
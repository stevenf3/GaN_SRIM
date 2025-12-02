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
calculation = 2
Al_concentration = 0.1
#ion_name = 'O'
for ion_name in ['Si', 'O']:
    for num_ions in [10000, 30000]:
        if ion_name == 'O':
            energy = 1.75e6  # in eV
        elif ion_name == 'Si':
            energy = 2.5e6  # in eV
        ion = Ion(ion_name, energy=energy)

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

        trim = TRIM(target, ion, number_ions=num_ions, angle_ions=0, calculation=calculation)

        #srim_exe = "C:\\Users\\steve\\Downloads\\SRIM-2013"
        srim_exe = './SRIM/SRIM-2013'
        results = trim.run(srim_exe)

        newpath = f'./SRIM/GaN/Oxygen/{energy/1e6}MeV_O_GaN_{num_ions/1000}k_ions/'
        if not os.path.exists(newpath):
            os.makedirs(newpath)

        TRIM.copy_output_files(srim_exe, newpath)

        df = IONIZ_df(newpath)
        df['Depth (nm)'] = df['Depth [Angstrom]'] / 10
        df['Total Ionization (eV/A)'] = df['Ionization by Ions [eV /(Angstrom-Ion)]'] + df['Ionization by Recoils [eV /(Angstrom-Ion)]']

        fig, ax = plt.subplots()
        ax.plot(df['Depth (nm)'], df['Total Ionization (eV/A)']*10, color='black', label='Total')
        ax.plot(df['Depth (nm)'], df['Ionization by Ions [eV /(Angstrom-Ion)]']*10, color='tab:red', linestyle='--', label='Electronic')
        ax.plot(df['Depth (nm)'], df['Ionization by Recoils [eV /(Angstrom-Ion)]']*10, color='tab:blue', linestyle='--', label='Nuclear')

        ax.set_xlabel('Depth [nm]', fontsize=14)
        ax.set_ylabel('Energy Loss [eV/nm]', fontsize=14)
        ax.legend(loc='upper right', fontsize=14)
        ax.axvline(x=2000, color='gray', linestyle='dotted')
        ax.tick_params(axis='both', which='major', labelsize=14)
        ax.text(1875, max(df['Total Ionization (eV/A)']*10)/2, 'GaN', rotation=90, verticalalignment='center', fontsize=12, color='gray', alpha=0.7)
        ax.text(2050, max(df['Total Ionization (eV/A)']*10)/2, 'AlN', rotation=90, verticalalignment='center', fontsize=12, color='gray', alpha=0.7)
        plt.tight_layout()
        energy_str = str(energy/1e6).replace('.', 'p')
        ions_str = str(num_ions/1000).replace('.', 'p')
        if calculation == 1:
            plt.savefig(f'./SRIM/GaN/Oxygen/Plots/GaN_{energy_str}MeV_{ion_name}_{ions_str}k_ions_KP.png', dpi=300)

        elif calculation == 2:
            plt.savefig(f'./SRIM/GaN/Oxygen/Plots/GaN_{energy_str}MeV_{ion_name}_{ions_str}k_ions_FULL.png', dpi=300)



        
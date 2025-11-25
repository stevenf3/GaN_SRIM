import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from icecream import ic

def E2RECOIL_df(foldername):
    df = pd.read_csv(foldername+'/E2RECOIL.txt', skiprows=27, delimiter='  ', names=['Depth [Angstrom]', 'Energy from Ions [eV /(Angstrom-Ion)]', 'Energy Absorbed By Recoils [eV /(Angstrom-Ion)]'])
    return(df)

def IONIZ_df(foldername):
    path = foldername + '/IONIZ.txt'

    with open(path, 'r') as file:
        lines = file.readlines()

    data_start = None
    for i, line in enumerate(lines):
        # Anchor on the actual header line: "(Ang)        IONS         RECOILS"
        if '(Ang' in line and 'IONS' in line and 'RECOILS' in line:
            data_start = i + 2  # skip header + dashed line
            break

    if data_start is None:
        raise ValueError("Could not find '(Ang) ... IONS ... RECOILS' header in IONIZ.txt")

    df = pd.read_csv(
        path,
        skiprows=data_start,
        sep=r"\s{2,}",  # split on 2+ spaces, robust to SRIM spacing
        engine='python',
        names=[
            'Depth [Angstrom]',
            'Ionization by Ions [eV /(Angstrom-Ion)]',
            'Ionization by Recoils [eV /(Angstrom-Ion)]'
        ]
    )

    return df

def LATERAL_df(foldername):
    df = pd.read_csv(foldername+'/LATERAL.txt', skiprows=39, delim_whitespace=True, skipinitialspace=True, index_col=None, encoding='latin-1', names=['Depth [Angstrom]', 'Lateral Proj. Range [Angstrom]', 'Projected Straggling [Angstrom]', 'Lateral Radial [Angstrom]', 'Radial Straggling [Angstrom]'])
    return(df) #PRINTING

def RANGE_df(foldername):

    with open(foldername+'/RANGE.txt', 'r') as file:
        lines = file.readlines()

    for i, line in enumerate(lines):
        if 'Ang.' in line and 'Ions' in line and 'Distribution' in line:
            data_start = i + 2
            break

    if 'FullCascades' in foldername:
        df = pd.read_csv(foldername+'/RANGE.txt', skiprows=data_start, delimiter='  ', names=['Depth', 'Ion Range', 'Target Recoils'])
    else:
        df = pd.read_csv(foldername+'/RANGE.txt', skiprows=data_start, delimiter='  ', names=['Depth', 'Ion Range', 'Target Recoils'])
    df['Ion Range'] = pd.to_numeric(df['Ion Range'])
    df['Target Recoils'] = pd.to_numeric(df['Target Recoils'])
    return(df)

def VACANCY_df(foldername):
    with open(foldername+'/VACANCY.txt', 'r') as file:
        lines = file.readlines()

    # Automatically find the line with the column units, which is right before the data
    for i, line in enumerate(lines):
        if 'Ang.' in line and 'IONS' in line and 'RECOILS' in line:
            data_start = i + 2
            break
        
    if 'FullCascades' in foldername:
        df = pd.read_csv(foldername+'/VACANCY.txt', skiprows=data_start, delimiter='  ', skipfooter=1, names=['Depth', 'Vacancies by Ions', 'Vacancies by Recoils'])
    else:
        df = pd.read_csv(foldername+'/VACANCY.txt', skiprows=data_start, delimiter='  ', skipfooter=1, names=['Depth', 'Vacancies by Ions', 'Vacancies by Recoils'], engine='python')
    df['Vacancies by Ions'] = pd.to_numeric(df['Vacancies by Ions'])
    df['Vacancies by Recoils'] = pd.to_numeric(df['Vacancies by Recoils'])
    return(df)

def Damage_Energy_df(foldername):
    recoils = E2RECOIL_df(foldername)
    ioniz = IONIZ_df(foldername)

    ioniz_by_recoils = ioniz['Ionization by Recoils [eV /(Angstrom-Ion)]']
    energy_absorbed_by_recoils = recoils['Energy Absorbed By Recoils [eV /(Angstrom-Ion)]']

    #damage_energy = energy_absorbed_by_recoils - ioniz_by_recoils

    damage_energy_df = pd.DataFrame()
    damage_energy_df['Depth [Angstrom]'] = recoils['Depth [Angstrom]']
    damage_energy_df['Damage Energy [ev/(Angstrom-Ion)]'] = energy_absorbed_by_recoils - ioniz_by_recoils
    return(damage_energy_df)

def fluence_from_damage_energy(damage_data, dpa,  displacement_E=40):
    return (dpa*2*displacement_E)/(0.8*damage_data['Damage Energy [ev/(Angstrom-Ion)]'])
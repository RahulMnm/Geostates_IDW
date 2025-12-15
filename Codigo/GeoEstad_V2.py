import pandas as pd
import numpy as np

import pygeostat as gs

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.pylab as pylab
from IPython.display import display, Math, Latex
from IPython.display import Image
import warnings
import math
# from tqdm.notebook import tqdm_notebook
from tqdm import tqdm
tqdm_notebook = tqdm 
from time import sleep
from tqdm import tqdm
import os
import sys
import seaborn as sns
import matplotlib as mpl
import cmocean 
import time

warnings.filterwarnings('ignore')
#------------------------------------------------
exedir = './exedir/'     
#------------------------------------------------
griddef_data_file = gs.GridDef (grid_file = 'griddef.txt')
#-----------------------------------------------
data_file = gs.DataFile ('GSM_Seam_Compositeset_fixed.dat', dh='DHID',  x = 'X', y = 'Y', z = 'Z')
#-----------------------------------------------
dataDHID=data_file['DHID'].unique()
#--------------------------------------------
data_file['DH_num'] = pd.factorize(data_file['DHID'])[0]+1
data_file['DH_num'] = data_file['DH_num'].astype(str)
#--------------------------------------------
data_final=data_file[['DH_num', 'X', 'Y', 'Z', 'MOIST', 'DOMCU', 'LithCode', 'MinCode']]
#---------------------------------------------
archivo_salida="GSM_Seam_Compositeset_fixed.out"
with open(archivo_salida, "w") as f:
    f.write("data\n")  
    f.write(f"{len(data_final.columns)}\n") 
    f.write("\n".join(data_final.columns) + "\n")  
    data_final.to_csv(f, sep=" ", index=False, header=False, float_format="%.6f") 
#------------------------------------------
#-----------------------------------------------------------
idw = gs.Program (program = exedir + 'kt3dn.exe', getpar = True)
#--------------------------------------------------------
parstr = """                 Parameters for KT3DN
                 ********************
START OF PARAMETERS:
GSM_Seam_Compositeset_fixed.out                      -file with data
1 2 3 4 5 0                      -  columns for DH,X,Y,Z,var,sec var
-1.0e21   1.0e21                 -  trimming limits
0                                -option: 0=grid, 1=cross, 2=jackknife
nofile                           -file with jackknife data
1   2   0    3    0              -   columns for X,Y,Z,vr and sec var
nofile                           -data spacing analysis output file (see note)
0    15                           -  number to search (0 for no dataspacing analysis, rec. 10 or 20) and composite length
0    100   0                     -debugging level: 0,3,5,10; max data for GSKV;output total weight of each data?(0=no,1=yes)
idwn.dbg-nkt3dn.sum              -file for debugging output (see note)
idw.out                          -file for kriged output (see GSB note)
110   925.000    50.0             -nx,xmn,xsiz
147   1525.000   50.0             -ny,ymn,ysiz
10    265.600    0.0            -nz,zmn,zsiz
1    1      1                    -x,y and z block discretization
1    6    0   0                  -min, max data for kriging,upper max for ASO,ASO incr
0      1                         -max per octant, max per drillhole (0-> not used)
300.0  300.0  0              -maximum search radii
 0.0   0.0   0.0                 -angles for search ellipsoid
1                                -0=SK,1=OK,2=LVM(resid),3=LVM((1-w)*m(u))),4=colo,5=exdrift,6=ICCK
2.302  0.6  0.8                  -  mean (if 0,4,5,6), corr. (if 4 or 6), var. reduction factor (if 4)
0 0 0 0 0 0 0 0 0                -drift: x,y,z,xx,yy,zz,xy,xz,zy
0                                -0, variable; 1, estimate trend
nofile                           -gridded file with drift/mean
4                                -  column number in gridded file
nofile                           -gridded file with keyout (see note)
0    1                           -  column (0 if no keyout) and value to keep
-1    0.01                          -nst, nugget effect
1    2.0  0.0   0.0   0.0        -it,cc,ang1,ang2,ang3
      300.0  300.0  300.0        -a_hmax, a_hmin, a_vert

Data spacing analysis explained:
The approximate data spacing (given a number of neighbours to use
and composite length for 3D kriging) is calculated as well as the distance to the nearest
neighbour. Results are summarized in the data spacing output file.

GSB explained:
Input and output grid files may be binary when running the program in grid mode.
This includes the optonal external and keyout files, as well as the output file. The program
assumes that a file is formatted as GSLIB-style binary (GSB) if a .gsb extension is detected.

Debugging levels explained:
0: no debugging output
3: get extra kriging information
5: get the above + GSK variance
10: get the above + kriging matrix info
Note1: idbg>=5 may involve a long run time
Note2: GSKV calculation uses search radius

Auto Search Optimization (ASO) explained:
Set min data for kriging to the negative of value
         ie: for min data = 2, set min data to -2
max data is then the lower limit for number of data
Provide a upper limit and increment
         ie: -4  8  12  1 means that
         4 is the min data for kriging
         and kriging will be performed with a max of 
         8, 9, 10, 11 and 12 data sequentially
The outputs are output as realizations from 
the lower limit to the upper limit (similar to SGSIM)

Keyout explained:
A keyout variable, matching the dimensions of the output grid, may be used to specify
whether each location should be estimated (value to keep) or unestimated (everything else). 
This has the potential to substatially increase execution speed when only interested in an
irregular sub-volume of the modeling grid. 

Invdist option explained:
Set nst to -1 for inverse distance
Inverse distance estimates are calculated with the anisotropy/angle information and weights as:
 weight(i)*=1/(h+c0(1))^(cc(1))
The ID weights are then scaled to sum to 1
"""
idw.run(parstr=parstr.format())
#----------------------------------------------
#--------------------------------------------
add = gs.Program (program = exedir + 'addcoord.exe', getpar = True)

parstr = """                  Parameters for ADDCOORD
                  ***********************

START OF PARAMETERS:
idw.out                         -file with data
idwcoord.out                      -file for output
1                                 -realization number
110   925.000    50.0             -nx,xmn,xsiz
147   1525.000    50.0             -ny,ymn,ysiz
10    265.600     0.0            -nz,zmn,zsiz
3 3 3                            -decimals for x, y, z (-1=exclude)
"""
add.run(parstr=parstr.format())

#--------------------------------------------
#--------------------------------------------

idwcoord = pd.read_csv('idwcoord.out', 
                 skiprows=7, 
                 delim_whitespace=True,  
                 names=['X', 'Y', 'Z', 'Estimate', 'EstimationVariance']) 

#----------------------------------------------

idwcoord.replace(-999.0, -1, inplace=True)

#----------------------------------------------
resultado = idwcoord.loc[
    (idwcoord['X'] == 1725.000) &   
    (idwcoord['Y'] == 1675.000) & 
    (idwcoord['Z'] == 264.000)
]

cols_num = ['X','Y','Z','Estimate']
print(resultado[cols_num].round(3).to_string(index=False))

#print(resultado)
idwcoord.to_csv("idw.csv", index=False, float_format="%.3f")

# 0.4135
# 34 Level	
# 52 row
# 156 column
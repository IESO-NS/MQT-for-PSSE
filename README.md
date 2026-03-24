# MQT-for-PSSE
Model Quality Testing (MQT) for PSSE is based on the open-source AEMO PSSE_DMAT scripts, modified for use with Nova Scotia Power Model Quality Testing standards. There may be errors and users outside of Nova Scotia Power will take all responsibility for their use. NSPI and its employees are not held responsible.

This set of scripts modifies the AEMO DMAT base set with the following changes:
  - Replaces the test naming convention to align with NSPI-TPR-014-1 Model Quality Testing.
  - Replaces the ZINGEN user written model with the standard library playback model.  This allows for the test bench to be used with both PSSE 34 and PSSE 35 interchangeably.
  - Adds support for the Miscellaneous User model which is used by the Nordex UDM wind farm controller model.  Allows channel inputs from the USRMSC VARs.
  - Adds ability to set the pre-fault grid voltage (instead of just P and Q) for the SMIB fault tests (T17, T18)
  - Includes a simple plotter (crtplt) which will generate pdfs for each test.

Tips:
  - For setting SCR of cases, ensure that scr_mva_base (in Settings.ini) is set to the Pmax of the test generator! (In the case of multiple generators, scr_mva_base should equal the total Pmax of the facility)
  - Ensure that the SMIB case contains a branch between the POI and the Grid Infinite Bus which can be edited by the script to set the proper fault level.
  - If q_pu or v_pu are set to 0.0 in the study ini files, this will ignore the adjustment for the study, using the sav case default. If Q=0 is desired, use q_pu = 0.0001.

Error Codes:
  - 1: Error in Case Setup
  - 2: Error in Case Initialization
  - 3: Error in Channel Setup
  - 4: Error in Running Study
  - 5: Error in Creating Plots (often due to lack of outfile or empty outfile)

Requirements:
 - Python 3.7 (32-bit) for PSSE 34
 - Python 3.11 (64-bit) for PSSE 35 and plotting script
 - PSSE 34 or PSSE 35

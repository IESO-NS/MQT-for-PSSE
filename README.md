# MQT-for-PSSE
Model Quality Testing for PSSE based on the open-source AEMO DMAT scripts.  

This set of scripts modifies the AEMO DMAT base set with the following changes:
  - Replaces the test naming convention to align with NSPI-TPR-014-1 Model Quality Testing.
  - Replaces the ZINGEN user written model with the standard library playback model.  This allows for the test bench to be used with both PSSE 34 and PSSE 35 interchangably.
  - Adds support for the Miscellaneous User model which is used by the Nordex UDM wind farm controller model.  Allows channel inputs from the USRMSC VARs.
  - Adds ability to set the pre-fault grid voltage (instead of just P and Q) for the SMIB fault tests (T17, T18)
  - Includes a simple plotter (crtplt) which will generate pdfs for each test.

Tips:
  - For setting SCR of cases, ensure that scr_mva_base (in Settings.ini) is set to the MVA base of the test generator! (In the case of multiple generators, scr_mva_base should equal the total base MVA of the facility)
  - Ensure that the SMIB case contains a branch between the POI and the Grid Infinite Bus which can be edited by the script to set the proper fault level. 

Error Codes:
  - 1: Error in Case Initialization
  - 2: Error in Channel Setup
  - 3: Error in Creating Plots (often due to lack of outfile or empty outfile)

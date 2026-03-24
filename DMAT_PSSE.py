"""
---------------------------------------------------------------------------------------------------
Acknowledgments:

This script is based on the original PSSE DMAT Scripts (v1.0) by Elliott Kuhlmann of AEMO.

Modifications were made by NSPI staff to enable compatibility with PSSE version 35.  Test names were 
changed to align with the NSPI Model Quality Testing process outlined in NSPI-TPR-014-3. Various 
changes to the python test scripts were made to align more directly with NSPI test practices.
----------------------------------------------------------------------------------------------------

"""

"""

Disclaimer:
AEMO has prepared this script to perform various dynamic studies to aid in assessing dynamic models. 
It is made available for use by participants and potential participants in the National Electricity 
Market on the following basis:
-   It is the user's responsibility to undertake its own assessment of the content of the script and 
    suitability for its intended use. 
-   AEMO does not warrant that the script is free from bugs or defects.
-   Results of studies using the scripts may not necessarily be replicated in other models, do not 
    provide any assurance of model acceptance, and are not a substitute for assessment processes 
    conducted by AEMO or Network Service Providers under the National Electricity Rules.

Accordingly, to the maximum extent permitted by law, AEMO and its officers, employees and consultants 
involved in the preparation of this script:
-   make no representation or warranty, express or implied, as to the accuracy, completeness or 
    suitability of the script for any purpose; and
-   are not liable (whether by reason of negligence or otherwise) for any defects or errors in the 
    script, omissions from it, or any use of or reliance on it. 

If you identify any errors in the information provided, please notify us at contact.connections@aemo.com.au. 
AEMO is unable to provide technical support relating to the application of this script for model 
testing processes.
-------------------------------------------------------------------------------------------------------------------------------------------------

PSSE DMAT Master Script:
************************
Script Version          1.0
Script Author           Elliott Kuhlmann
Version Author          Elliott Kuhlmann
Script Description      The overarching 'master' which launches all other PSSE DMAT scripts 

-------------------------------------------------------------------------------------------------------------------------------------------------

"""

import os, glob, sys, time, subprocess
from shutil import copyfile
from datetime import datetime
from multiprocessing import cpu_count

from configparser import ConfigParser
    
dir_path = os.path.dirname(os.path.realpath(__file__))
os.chdir(dir_path)

class LOG:
    
    def __init__(self, location, file_name):
        self.location = os.path.join(location,file_name)
        self.LOG = open(self.location, 'w')
        self.LOG.close()
    
    def write(self, text, Print=True):
        self.LOG = open(self.location, 'a')
        self.LOG.write(text+'\n')
        self.LOG.close()
        if Print: print(text)
        
class Master:

    def __init__(self):
        #Generic Variables setup-------------------------------------------------
        self.Start_Time = datetime.now()
        self.Study_Name = str(self.Start_Time.strftime("%Y%m%d-%H%M%S"))+'_Study'
        self.location = dir_path
        self.Case_Settings_File = os.path.join(self.location, 'Settings.ini')
        self.Case_Settings = self.read_inputs(self.Case_Settings_File)  
        self.Output_folder = os.path.join(self.location, 'Outputs\\')
        self.PSSE_case_location = os.path.join(self.location, 'Case\\')
        self.SAV = glob.glob(os.path.join(self.PSSE_case_location,'*.sav'))[0]
        self.DYR = glob.glob(os.path.join(self.PSSE_case_location,'*.dyr'))[0]
        if 'zingen' in os.path.basename(self.DYR).lower(): 
            self.DYR = glob.glob(os.path.join(self.PSSE_case_location,'*.dyr'))[1]
            self.DYR_ZINGEN = glob.glob(os.path.join(self.PSSE_case_location,'*.dyr'))[0]
        elif len(glob.glob(os.path.join(self.PSSE_case_location,'*.dyr'))) > 1:
            self.DYR_ZINGEN = glob.glob(os.path.join(self.PSSE_case_location,'*.dyr'))[1]
        else:
            self.DYR_ZINGEN = "None"
        self.DLL_folder = self.PSSE_case_location
        
        self.LOG = LOG(self.Output_folder, str(self.Study_Name)+'.txt')

        #Subprocess Management Variables-------------------------------------------------
        if str(self.Case_Settings['Settings']['psse_ver']) == '35':
            self.python_location = "-3.11" #PSSE version 35 requires a 64-bit version of python 3 installed. If unsure, check cmd with py -0p
        elif str(self.Case_Settings['Settings']['psse_ver']) == '34':
            self.python_location = "-3.7-32" #PSSE version 34 requires version 3.7 (32-bit version) specifically
        else:
            self.python_location = "-2.7"
        self.study_scripts_location = os.path.join(self.location, 'Study Scripts\\')
        self.study_scripts = glob.glob(os.path.join(self.study_scripts_location,'*.py'))
        self.pool = int(cpu_count()-1)
        self.active_studies = []
        self.completed_studies = []
        self.Studies = self.Studies_Filter(self.Case_Settings['Settings']['studies'].replace(' ','').split(','))
        
        
        self.LOG.write('----------------------------------------------------------------')
        self.LOG.write('Study Name: <'+str(self.Study_Name)+'>')
        self.LOG.write('Studies: <'+str(self.Studies)+'>')
        self.LOG.write('Study Scripts Directory: <'+str(self.study_scripts_location)+'>')
        self.LOG.write('Study Scripts: <'+str(self.study_scripts)+'>')
        self.LOG.write('Number of Cores: <'+str(self.pool)+'>')
        self.LOG.write('Python Executable Location: <'+str(self.python_location)+'>')
        self.LOG.write('Output Directory: <'+str(self.Output_folder)+'>')
        self.LOG.write('Settings Config: <'+str(self.Case_Settings_File)+'>')
        self.LOG.write('PSSE Case Directory: <'+str(self.PSSE_case_location)+'>')
        self.LOG.write('PSSE Case: <'+str(self.SAV)+'>')
        self.LOG.write('PSSE DYR: <'+str(self.DYR)+'>')
        self.LOG.write('PSSE ZINGEN DYR: <'+str(self.DYR_ZINGEN)+'>')
        self.LOG.write('PSSE DLL Folder: <'+str(self.DLL_folder)+'>')
        self.LOG.write('Start Time: <'+str(self.Start_Time.strftime("%Y-%m-%d %H:%M:%S"))+'>')
        self.LOG.write('----------------------------------------------------------------\n')
        
        self.LOG.write('Variable Setup Complete')
        
        #Main functional code begin--------------------------------------
        self.Setup_Output_Folders()
        
        self.Dispatch_Studies()
        
        self.LOG.write('Study '+str(self.Study_Name)+' Completed at '+str(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    def parse_list(self, s):
        if '\n' in s: s.replace('\n','')
        vals = list(constant_eval(self, s))
        return vals 
        
    def parse_string_list(s):
        return [val.strip() for val in s.split(',')]

    def read_inputs(self, file):
        config = ConfigParser(empty_lines_in_values=False,default_section='Settings', converters={'list':self.parse_list,'strlist':self.parse_string_list}) 
        config.read(file)
        return config
    
    def Studies_Filter(self, Studies):
        Filtered_Studies = []
        self.Study_Details = {}
        
        #Check Validity of Each Study in Settings File---------------
        for Study in Studies:
            #Checking for study double ups---
            if not Study in Filtered_Studies:   
                for study_script in self.study_scripts:
                    study_script_name = os.path.basename(study_script).replace('.py','')
                    #Checking if a Script Exists to Run the Study---
                    if '-' in study_script_name:
                        if int(study_script_name.split('-')[0]) <= int(Study) <= int(study_script_name.split('-')[1]):
                            Filtered_Studies.append(Study)
                            self.Study_Details[Study] = {'SCRIPT': study_script}
                            break
                    else:
                        if int(study_script_name) == int(Study):
                            Filtered_Studies.append(Study)
                            self.Study_Details[Study] = {'SCRIPT': study_script}
                            break

        return Filtered_Studies
        
    def Setup_Output_Folders(self):
        self.LOG.write('Creating Study Output Folders:')
        
        #Creating Output Folders For Each Study---------------
        DateTime_sctring = str(self.Start_Time.strftime("%Y%m%d-%H%M%S"))
        
        for Study in self.Studies:
            Study_Folder = os.path.join(self.Output_folder, DateTime_sctring+'_'+str(Study)+'\\')
            os.mkdir(Study_Folder)
            self.Study_Details[Study]['DIR'] = Study_Folder
            self.LOG.write('    Created Folder For Study '+str(Study)+' <'+str(Study_Folder)+'>')
            
        self.LOG.write('    Study Output Folders Creation Complete')
        
    def Dispatch_Studies(self):
        self.LOG.write('Dispatching Studies:')
        self.error_studies = []  # Optional: Store error studies for later use

        while len(self.completed_studies) < len(self.Studies):

            # Launch a Study if a Core is Available---------------
            if len(self.active_studies) < self.pool:
                for Study in self.Studies:
                    if (not Study in self.completed_studies) and (not Study in self.active_studies):
                        self.active_studies.append(Study)
                        print(self.python_location, self.Study_Details[Study]['SCRIPT'], Study, self.SAV, self.DYR, self.DLL_folder, self.Case_Settings_File, self.Study_Details[Study]['DIR'], self.DYR_ZINGEN)
                        command_line_arguments = ["py", self.python_location, self.Study_Details[Study]['SCRIPT'], Study, self.SAV, self.DYR, self.DLL_folder, self.Case_Settings_File, self.Study_Details[Study]['DIR'], self.DYR_ZINGEN]
                        print("\r\n\r\n")
                        print("     @@@@@@@@@@@@@@@@@@")
                        print(command_line_arguments)
                        print("     @@@@@@@@@@@@@@@@@@")
                        print("\r\n\r\n")
                        self.Study_Details[Study]['PROCESS'] = subprocess.Popen(command_line_arguments)
                        self.LOG.write('Launched Study '+str(Study)+' With Command Line Arguments: '+str(command_line_arguments), False)
                        break

            # Check if Any Studies Have Completed---------------
            for Study in self.active_studies[:]:  # Iterate over a copy to allow removal
                process = self.Study_Details[Study]['PROCESS']
                if process.poll() is not None:
                    self.completed_studies.append(Study)
                    self.active_studies.remove(Study)
                    # Check the return code
                    if process.returncode != 0:
                        self.error_studies.append(Study)
                        self.LOG.write('Study '+str(Study)+' Completed with ERROR (return code: '+str(process.returncode)+')')
                    else:
                        self.LOG.write('Study '+str(Study)+' Marked as Complete')

            # Wait... i.e. Avoid Excessive Iterations---------------
            time.sleep(5)

        if self.error_studies:
            self.LOG.write('All Studies Completed. Errors in: ' + str(self.error_studies))
        else:
            self.LOG.write('All Studies Completed Successfully')
            
            
if __name__ == '__main__':
    
    Master()
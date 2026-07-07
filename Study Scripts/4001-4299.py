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

PSSE DMAT Study Script 126-130:
*******************************
Script Version          1.0
Script Author           Elliott Kuhlmann
Version Author          Elliott Kuhlmann
Script Description      Launched by DMAT_PSSE.py to run DMAT Tests 126 to 130
                        Creates MFRT log files which are utilised by the PSCAD DMAT component 
                        to apply the same tests

-------------------------------------------------------------------------------------------------------------------------------------------------

"""

import os, sys, time, math, glob, random
from shutil import copyfile
from datetime import datetime
from configparser import ConfigParser
import addchans
        
dir_path = os.path.dirname(os.path.realpath(__file__))
os.chdir(dir_path)

def import_PSSE(Version=34):
    
    def setup_path_v32(): #Not used

        psse_location = 'C:\\Program Files (x86)\\PTI\\PSSE32\\PSSBIN'
        psspy_location = 'C:\\Program Files (x86)\\PTI\\PSSE32\\PSSBIN'
        if 'psse' not in os.environ['PATH'].lower():
            sys.path.append(psse_location)
            os.environ['PATH'] += ';' + psse_location
        sys.path.insert(0,psspy_location)

    def setup_path_v34():

        psse_location = 'C:\\Program Files (x86)\\PTI\\PSSE34\\PSSBIN'
        psspy_location = 'C:\\Program Files (x86)\\PTI\\PSSE34\\PSSPY37'
        if 'psse' not in os.environ['PATH'].lower():
            sys.path.append(psse_location)
            os.environ['PATH'] += ';' + psse_location
        sys.path.insert(0,psspy_location)
        
        
    if Version == 34:
        setup_path_v34()
        import psse34
    elif Version == 35:
        import psse35
    else:
        print("Invalid PSSE Version Passed to \'import_PSSE\' Function")
        
    global psspy
    global _i
    global _f
    global _s
    global redirect
    global dyntools
    
    import psspy
    import redirect
    import dyntools
    
    psspy.throwPsseExceptions = True
    psspy.psseinit()   
    
    _i = psspy.getdefaultint()
    _f = psspy.getdefaultreal()
    _s = psspy.getdefaultchar()
    
    return      
    
class LOG:
    
    def __init__(self, location, file_name):
        self.location = os.path.join(location,file_name)
        self.LOG = open(self.location, 'w')
        self.LOG.close()
    
    def write(self, text, Print=False):
        self.LOG = open(self.location, 'a')
        self.LOG.write(text+'\n')
        self.LOG.close()
        if Print: print(text)
    
class Master:

    def __init__(self):
        #Variables setup-------------------------------------------------   
        self.Start_Time = datetime.now()        
        self.location = dir_path
    
        self.Study_Number = sys.argv[1]
        self.Study_Config_File = os.path.realpath(__file__).replace('.py','.ini')
        self.Study_Config = self.read_inputs(self.Study_Config_File)
        
        self.Outputs = sys.argv[6]
        os.chdir(self.Outputs)
        
        self.Case = os.path.join(self.Outputs, os.path.basename(sys.argv[2])); copyfile(sys.argv[2], self.Case)
        self.Case_New = self.Case.replace('.sav','_New.sav'); copyfile(self.Case, self.Case_New)
        self.DYR = os.path.join(self.Outputs, os.path.basename(sys.argv[3])); copyfile(sys.argv[3], self.DYR)
        self.DLLs_Folder = sys.argv[4]
        self.DLLs = self.Get_DLLs()
        self.Case_Settings_File = os.path.join(self.Outputs, os.path.basename(sys.argv[5])); copyfile(sys.argv[5], self.Case_Settings_File)
        self.Case_Settings = self.read_inputs(self.Case_Settings_File)
        self.OutFile = os.path.join(self.Outputs, str(self.Study_Number)+'.out')
        
        #Log Settings-------------------------------------------------
        self.LOG = LOG(self.Outputs, str(self.Study_Number)+'.txt')
        
        self.LOG.write('----------------------------------------------------------------')
        self.LOG.write('Study Name: <'+str(self.Study_Config['Settings']['study_title'])+'>')
        self.LOG.write('Study Number: <'+str(self.Study_Number)+'>')
        self.LOG.write('Output Directory: <'+str(self.Outputs)+'>')
        self.LOG.write('Study Config: <'+str(self.Study_Config_File)+'>')
        self.LOG.write('Settings Config: <'+str(self.Case_Settings_File)+'>')
        self.LOG.write('PSSE Case: <'+str(self.Case)+'>')
        self.LOG.write('PSSE DYR: <'+str(self.DYR)+'>')
        self.LOG.write('PSSE DLLs: <'+str(self.DLLs)+'>')
        self.LOG.write('PSSE Out File: <'+self.OutFile+'>')
        self.LOG.write('Start Time: <'+str(self.Start_Time.strftime("%Y-%m-%d %H:%M:%S"))+'>')
        self.LOG.write('----------------------------------------------------------------\n')
        
        self.LOG.write('Variable Setup Complete')
        
        #PSSE setup-------------------------------------------------        
        psseVer = int(self.Case_Settings['Settings']['psse_ver'])
        import_PSSE(psseVer)
        self.LOG.write('PSSE Imported')
        
        ierr = self.Setup_Case()
        if ierr:
            self.LOG.write('PSSE Setup Failed. Ending Study...')
            sys.exit(1)
        self.LOG.write('PSSE Setup Complete')
        
        self.chani = 1              #PSSE channel index
        self.iterations = int(self.Case_Settings['Settings']['iterations'])
        self.accel_factor = float(self.Case_Settings['Settings']['accel_factor'])
        self.tolerance = float(self.Case_Settings['Settings']['tolerance'])
        self.freq_filt = float(self.Case_Settings['Settings']['freq_filt'])
        self.timestep = float(self.Case_Settings['Settings']['timestep'])
        self.NetFreqDependance = int(self.Case_Settings['Settings']['NetFreqDependance'])
        
        manual_override_dynParam = False
        
        if manual_override_dynParam:
            self.iterations = 250
            self.accel_factor = 0.2
            self.tolerance = 0.0001
            self.freq_filt = 0.008
            self.timestep = 0.001
            self.NetFreqDependance = 1
    
        #Main functional code begin--------------------------------------
        try:
            self.Initialise_Case()
        except:
            sys.exit(2)
        
        try:
            #self.Channel_Setup()
            self.chani = addchans.addChans(self.Case_Settings, self.LOG, self.chani)
        except:
            sys.exit(3)
        
        ierr = self.Run_Study()
        if ierr:
            self.LOG.write('PSSE Run Failed. Ending Study...')
            sys.exit(4)  
        
        self.LOG.write('Study '+str(self.Study_Number)+' Completed at '+str(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        
        self.crtplt()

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

    def Get_DLLs(self):
        DLLs = glob.glob(os.path.join(self.DLLs_Folder,'*.dll'))
        DLLs_New = []
        for indx, DLL in enumerate(DLLs):
            DLLs_New.append(os.path.join(self.Outputs, os.path.basename(DLL)))
            copyfile(DLL, DLLs_New[indx])   
        return DLLs_New
    
    def Solve(self):
        # psspy.fnsl([0,0,0,1,0,0,99,0])
        # psspy.fnsl([0,0,0,1,0,0,99,0])
        psspy.fdns([1, #tap adjustment flag (0=disable, 1=enable stepping adjustment, 2=enable direct adjustment)
                    2, #area interchange adjustment flag (0=disable, 1=enable using tie line flows only, 2=enable using tie line flows and loads)
                    1, #phase shift adjustment flag (0=disable, 1=enable)
                    1, #dc tap adjustment flag (0=disable, 1=enable)
                    1, #switched shunt adjustment flag (0=disable, 1=enable, 2=enable continuous mode, disable discrete mode)
                    0, #flat start flag (0=do not flat start, 1=flat start)
                    0, #var limit flag (0=apply var limits immediately, >0=apply var limits on iteration n (or sooner if mismatch gets small), -1=ignore var limits)
                    0, #non-divergent solution flag (0=disable, 1=enable)
                    ])
        psspy.fdns([1, #tap adjustment flag (0=disable, 1=enable stepping adjustment, 2=enable direct adjustment)
                    2, #area interchange adjustment flag (0=disable, 1=enable using tie line flows only, 2=enable using tie line flows and loads)
                    1, #phase shift adjustment flag (0=disable, 1=enable)
                    1, #dc tap adjustment flag (0=disable, 1=enable)
                    1, #switched shunt adjustment flag (0=disable, 1=enable, 2=enable continuous mode, disable discrete mode)
                    0, #flat start flag (0=do not flat start, 1=flat start)
                    0, #var limit flag (0=apply var limits immediately, >0=apply var limits on iteration n (or sooner if mismatch gets small), -1=ignore var limits)
                    0, #non-divergent solution flag (0=disable, 1=enable)
                    ])
        blown_up = psspy.solved()   
        if blown_up != 0: return False
        return True
    
    def Setup_Case(self):
        #Applying PSSE Settings---------------
        psspy.throwPsseExceptions = True
        psspy.base_frequency(60.0)
        
        #Opening PSSE Case---------------
        psspy.case(self.Case_New)   
        self.LOG.write('PSSE Case Loaded')

        #Setting up progress, alert and report files---------------
        psspy.progress_output(2,os.path.join(self.Outputs,"Progress.DAT"),[0,0])
        psspy.alert_output(2,os.path.join(self.Outputs,"Alert.DAT"),[0,0])
        psspy.report_output(2,os.path.join(self.Outputs,"Report.DAT"),[0,0])    
        self.LOG.write('Report Files Created:')
        self.LOG.write('    <'+str(os.path.join(self.Outputs,"Progress.DAT"))+'>')
        self.LOG.write('    <'+str(os.path.join(self.Outputs,"Alert.DAT"))+'>')
        self.LOG.write('    <'+str(os.path.join(self.Outputs,"Report.DAT"))+'>')
        
        #Solving and Saving---------------
        solved = self.Solve()
        if not solved: self.LOG.write('Case Blown-Up: Run Ending'); return True
        self.LOG.write('Case Solved OK')
        
        ierr = psspy.save(self.Case_New)
        if ierr: self.LOG.write('Could Not Save the Case: Run Ending'); return True
        self.LOG.write('Saved the Case')
        
        #Grabbing Settings File Parameters---------------
        flt_splt_ratio = float(self.Case_Settings['Settings']['flt_splt_ratio'])
        flt_bus_1 = int(self.Case_Settings['Settings']['flt_bus_1'])
        flt_bus_2 = int(self.Case_Settings['Settings']['flt_bus_2'])
        flt_bus_3 = int(self.Case_Settings['Settings']['flt_bus_3'])
        flt_line_1_2_id = str(self.Case_Settings['Settings']['flt_line_1_2_id'])
        flt_line_2_3_id = str(self.Case_Settings['Settings']['flt_line_2_3_id'])
        
        scr = float(self.Study_Config[str(self.Study_Number)]['scr'])
        xr = float(self.Study_Config[str(self.Study_Number)]['xr'])
        scr_mva_base = float(self.Case_Settings['Settings']['scr_mva_base'])
        
        #Applying Network Impedance and Fault Split---------------
        ierr, bus_KV = psspy.busdat(flt_bus_1,'KV')
        if ierr: self.LOG.write('Failed To Get BUS KV of flt_bus_1: '+str(flt_bus_1)); return True
        self.bus_KV = bus_KV
        Zbase = (float(bus_KV)**2)/100.0
        
        if scr == 0.0 or xr == 0.0:
            rs = float(self.Case_Settings['Settings']['rs'])
            xs = float(self.Case_Settings['Settings']['xs'])
        else:
            rs = math.sqrt(((1.0/scr)**2)/(xr**2+1.0))*((float(bus_KV)**2)/scr_mva_base)
            xs = rs*xr
        
        if flt_splt_ratio == 0.0: flt_splt_ratio = 0.000001
        
        self.LOG.write('Using ZBASE = '+str(Zbase)+' and BUSKV = '+str(bus_KV)+', Applying a Network Impedance of R = '+str(rs/Zbase)+'pu and X = '+str(xs/Zbase)+'pu')
        psspy.branch_chng_3(flt_bus_1,flt_bus_2,flt_line_1_2_id,[_i,_i,_i,_i,_i,_i],[rs*flt_splt_ratio/Zbase, xs*flt_splt_ratio/Zbase,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f],[_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f],_s)
        psspy.branch_chng_3(flt_bus_2,flt_bus_3,flt_line_2_3_id,[_i,_i,_i,_i,_i,_i],[rs*(1.0-flt_splt_ratio)/Zbase, xs*(1.0-flt_splt_ratio)/Zbase,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f],[_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f],_s)
        self.LOG.write('Updated Lines '+str(flt_bus_1)+'-'+str(flt_bus_2)+' & '+str(flt_bus_2)+'-'+str(flt_bus_3)+' With Network Impedance Rs='+str(rs)+', Xs='+str(xs))

        #Solving and Saving---------------
        solved = self.Solve()
        if not solved: self.LOG.write('Case Blown-Up: Run Ending'); return True
        self.LOG.write('Case Solved OK')
        
        ierr = psspy.save(self.Case_New)
        if ierr: self.LOG.write('Could Not Save the Case: Run Ending'); return True
        self.LOG.write('Saved the Case')
        
        #Setting Machines to correct P and Q setpoints---------------
        machine_buses = self.Case_Settings['Settings']['machine_buses'].split(',')
        machine_ids = self.Case_Settings['Settings']['machine_ids'].split(',')
        
        P_pu = float(self.Study_Config[str(self.Study_Number)]['p_pu'])
        if P_pu > 1.0: P_pu = 1.0
        
        V_pu = False
        Q_pu = False
        
        try: # if both Q_pu and V_pu are specified in the ini file, Q_pu will be preferred
            Q_pu = float(self.Study_Config[str(self.Study_Number)]['q_pu'])
        except:
            try:
                V_pu = float(self.Study_Config[str(self.Study_Number)]['v_pu'])
            except:
                pass
                
        if Q_pu != False: #NOTE: if q_pu is specified as 0.0, this is treated as False by python code. The Q setpoint will be ignored. If Q=0 is desired, set q_pu=0.0001

            if P_pu > 1.0: P_pu = 1.0
            if Q_pu > 1.0: Q_pu = 1.0
            
            self.LOG.write('Setting Machine P and Q Values (Assumes Machine of Correct Type to Apply Q Setpoint):')
            for indx, Machine_Bus in enumerate(machine_buses):
            
                ierr, Pmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'PMAX')
                ierr, Qmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'QMAX')
                if ierr: self.LOG.write('   Could Not Grab Qmax or Pmax Value From Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus))); return True
                        
                if float(self.Case_Settings['Settings']['enable_mvar_setting']):
                    new_mvar_set = self.Case_Settings['Settings']['new_mvar_set']
                    if 'pu' in new_mvar_set:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'].replace('pu',''))
                    else:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'])/Qmax
                        
                    self.LOG.write('    Retreived Forced Reactive Power Setpoint of '+str(Q_pu)+'pu to Apply to Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus)))

                psspy.machine_chng_2(int(Machine_Bus),str(machine_ids[indx]).strip(),[_i,_i,_i,_i,_i,_i],[Pmax*P_pu,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f])
                self.LOG.write('    P Setpoint Changed to '+str(Pmax*P_pu)+' in Machine '+str(machine_ids[indx]).strip()+' at Bus '+str(int(Machine_Bus)).strip())

                #Solving and Saving---------------
                solved = self.Solve()
                if not solved: self.LOG.write(' Case Blown-Up: Run Ending'); return True
                self.LOG.write('    Case Solved OK')
                    
                psspy.machine_chng_2(int(Machine_Bus),str(machine_ids[indx]).strip(),[_i,_i,_i,_i,_i,_i],[_f,Qmax*Q_pu,Qmax*Q_pu,Qmax*Q_pu,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f])
                self.LOG.write('    Q Setpoint Changed to '+str(Qmax*Q_pu)+' in Machine '+str(machine_ids[indx]).strip()+' at Bus '+str(int(Machine_Bus)).strip())
                
                try:
                    psspy.purgcapcurve(int(Machine_Bus),str(machine_ids[indx]).strip())
                except:
                    pass
                    
                #Solving and Saving---------------
                solved = self.Solve()
                if not solved: self.LOG.write(' Case Blown-Up: Run Ending'); return True
                self.LOG.write('    Case Solved OK')
                
                ierr = psspy.save(self.Case_New)
                if ierr: self.LOG.write('   Could Not Save the Case: Run Ending'); return True
                self.LOG.write('    Saved the Case')
        
        elif V_pu != False:

            self.LOG.write('Setting Machine P and V (POI) Values:')
            for indx, Machine_Bus in enumerate(machine_buses):
            
                ierr, Pmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'PMAX')
                ierr, Qmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'QMAX')
                if ierr: self.LOG.write('   Could Not Grab Qmax or Pmax Value From Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus))); return True
                        
                if float(self.Case_Settings['Settings']['enable_mvar_setting']):
                    new_mvar_set = self.Case_Settings['Settings']['new_mvar_set']
                    if 'pu' in new_mvar_set:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'].replace('pu',''))
                    else:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'])/Qmax
                        
                    self.LOG.write('    Retreived Forced Reactive Power Setpoint of '+str(Q_pu)+'pu to Apply to Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus)))
                    
                psspy.machine_chng_2(int(Machine_Bus),str(machine_ids[indx]).strip(),[_i,_i,_i,_i,_i,_i],[Pmax*P_pu,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f])
                self.LOG.write('    P Setpoint Changed to '+str(Pmax*P_pu)+' in Machine '+str(machine_ids[indx]).strip()+' at Bus '+str(int(Machine_Bus)).strip())
                
                psspy.plant_chng_4(infinite_bus, inode = 0, realar1 = V_pu)
                self.LOG.write('    POI V Setpoint Changed to '+str(V_pu)+' at Bus '+str(int(infinite_bus)).strip())

                #Solving and Saving---------------
                solved = self.Solve()
                if not solved: self.LOG.write(' Case Blown-Up: Run Ending'); return True
                self.LOG.write('    Case Solved OK')
                
                ierr = psspy.save(self.Case_New)
                if ierr: self.LOG.write('   Could Not Save the Case: Run Ending'); return True
                self.LOG.write('    Saved the Case')
        
        else:

            if P_pu > 1.0: P_pu = 1.0
            if Q_pu > 1.0: Q_pu = 1.0
            
            self.LOG.write('Setting Machine P (Assumes Machine of Correct Type to Apply Q Setpoint):')
            for indx, Machine_Bus in enumerate(machine_buses):
            
                ierr, Pmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'PMAX')
                ierr, Qmax = psspy.macdat(int(Machine_Bus), str(machine_ids[indx]).strip(), 'QMAX')
                if ierr: self.LOG.write('   Could Not Grab Qmax or Pmax Value From Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus))); return True
                        
                if float(self.Case_Settings['Settings']['enable_mvar_setting']):
                    new_mvar_set = self.Case_Settings['Settings']['new_mvar_set']
                    if 'pu' in new_mvar_set:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'].replace('pu',''))
                    else:
                        Q_pu = float(self.Case_Settings['Settings']['new_mvar_set'])/Qmax
                        
                    self.LOG.write('    Retreived Forced Reactive Power Setpoint of '+str(Q_pu)+'pu to Apply to Machine '+str(machine_ids[indx])+' at Bus '+str(int(Machine_Bus)))
                    psspy.machine_chng_2(int(Machine_Bus),str(machine_ids[indx]).strip(),[_i,_i,_i,_i,_i,_i],[_f,Qmax*Q_pu,Qmax*Q_pu,Qmax*Q_pu,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f])

                psspy.machine_chng_2(int(Machine_Bus),str(machine_ids[indx]).strip(),[_i,_i,_i,_i,_i,_i],[Pmax*P_pu,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f,_f])
                if Q_pu == False:
                    self.LOG.write('    P Setpoint Changed to '+str(Pmax*P_pu)+' in Machine '+str(machine_ids[indx]).strip()+' at Bus '+str(int(Machine_Bus)).strip())
                else:
                    self.LOG.write('    P and Q Setpoints Changed to '+str(Pmax*P_pu)+' & '+str(Qmax*Q_pu)+' in Machine '+str(machine_ids[indx]).strip()+' at Bus '+str(int(Machine_Bus)).strip())
                
                #Solving and Saving---------------
                solved = self.Solve()
                if not solved: self.LOG.write(' Case Blown-Up: Run Ending'); return True
                self.LOG.write('    Case Solved OK')
                
                ierr = psspy.save(self.Case_New)
                if ierr: self.LOG.write('   Could Not Save the Case: Run Ending'); return True
                self.LOG.write('    Saved the Case')
       
        self.LOG.write('All Machine Setpoints Applied')
        
        return False
    
    def Initialise_Case(self):
        self.LOG.write('PSSE Case Initialisation:')
        
        #Initialisation---------------
        psspy.cong(0)
        psspy.conl(0,1,1,[0,0],[ 100.0,0.0,0.0, 100.0])                                                     #convert loads and generators
        psspy.conl(0,1,2,[0,0],[ 100.0,0.0,0.0, 100.0])                                                     
        psspy.conl(0,1,3,[0,0],[ 100.0,0.0,0.0, 100.0])
        self.LOG.write('    Converter Loads and Generators')        
        psspy.ordr(0)                                                                                       
        psspy.fact()    
        psspy.tysl(0)
        self.LOG.write('    Ordered and Factorised')

        #Add Libraries (DLL's)---------------
        for DLL in self.DLLs: 
            psspy.addmodellibrary(DLL)
            self.LOG.write('    Loaded DLL <'+str(DLL)+'>')
        
        #Add DYR Files---------------
        psspy.dyre_new([1,1,1,1], self.DYR,"","","")
        self.LOG.write('    Loaded DYR <'+str(self.DYR)+'>')

        #Simulation Settings---------------
        psspy.dynamics_solution_param_2([self.iterations,_i,_i,_i,_i,_i,_i,_i],[self.accel_factor,\
                                        self.tolerance, self.timestep, self.freq_filt,_f,_f,_f,_f])         #setup dynamics parameters 
                
        psspy.set_netfrq(self.NetFreqDependance)
                
        self.LOG.write('    Set Simulation Parameters:')
        self.LOG.write('        Iterations: '+str(self.iterations))
        self.LOG.write('        Acceleration Factor: '+str(self.accel_factor))
        self.LOG.write('        Tolerance: '+str(self.tolerance))
        self.LOG.write('        Timestep: '+str(self.timestep))
        self.LOG.write('        Frequency Filter: '+str(self.freq_filt))
        self.LOG.write('        Network Frquency Dependance: '+str(self.NetFreqDependance))                                                                             

        machine_bus_1 = int(self.Case_Settings['Settings']['machine_buses'].split(',')[0])
        machine_id_1 = str(self.Case_Settings['Settings']['machine_ids'].split(',')[0]).strip()
        
        psspy.set_relang(1,machine_bus_1,machine_id_1)                                                      #set relative machine angle for simulation
        self.LOG.write('    Set Relative Machine Angle to Machine at Bus '+str(machine_bus_1)+', ID '\
                       +str(machine_id_1))

        psspy.strt(0,"")                                                                                    #initialise dynamic sim.
        psspy.strt(0,"")
        psspy.strt(0,"")
        psspy.strt(0,"")
        
        self.LOG.write('    PSSE Case Initialisation Complete')
    
	# Not used in this module anymore, see external addchans.py instead
    def Channel_Setup(self):
        self.LOG.write('Setting Up Output Channels:')
        
        #Pull Machine Data---------------
        machine_buses = self.Case_Settings['Settings']['machine_buses'].split(',')
        machine_ids = self.Case_Settings['Settings']['machine_ids'].split(',')
        
        #Setup Machine Channels---------------
        for indx, machine_bus in enumerate(machine_buses):
            psspy.machine_array_channel([self.chani,4,int(machine_bus)],str(machine_ids[indx]).strip(),'Voltage_'+str(machine_bus)+'_'+str(machine_ids[indx]))
            self.chani += 1
            psspy.machine_array_channel([self.chani,2,int(machine_bus)],str(machine_ids[indx]).strip(),'Pelec_'+str(machine_bus)+'_'+str(machine_ids[indx]))
            self.chani += 1
            psspy.machine_array_channel([self.chani,3,int(machine_bus)],str(machine_ids[indx]).strip(),'Qelec_'+str(machine_bus)+'_'+str(machine_ids[indx]))
            self.chani += 1
            self.LOG.write('    Setup PQV Channels for Machine at Bus '+str(machine_bus)+', ID '+str(machine_ids[indx]))
        
        #Setup User Defining VAR Channels---------------
        VAR_Channels = self.Case_Settings['Settings']['var_channels'].replace(' ','')
        
        if not VAR_Channels.strip() == '':
            Channels = VAR_Channels.split('],')
            Channels = [Chan.replace(']','').replace('[','').split(',') for Chan in Channels]
            
            for Channel in Channels:
                if str(Channel[2]) == 'USRMSC':
                    ierr, L = psspy.cctmind_msco(int(Channel[0]),'VAR')
                elif str(Channel[1]) == 'USRBUS':
                    ierr, L = psspy.cctmind_buso(int(Channel[0]),str(Channel[2]),'VAR')
                else:
                    try:
                        ierr, L = psspy.mdlind(int(Channel[0]), str(Channel[1]), str(Channel[2]), 'VAR')
                        if L == None: raise Exception('L Value of None')
                    except:
                        ierr, L = psspy.windmind(int(Channel[0]), str(Channel[1]), str(Channel[2]), 'VAR')

                ierr = psspy.var_channel([self.chani, L+int(Channel[3])], str(Channel[4]))
                self.chani += 1
                self.LOG.write('    Setup VAR Channel L+'+str(int(Channel[3]))+' for Machine '+str(Channel[2])+' Model at Bus '+str(Channel[0])+', ID '+str(Channel[1]))

        #Setup POC Channels---------------  
        poc_bus = int(self.Case_Settings['Settings']['poc_bus'])
        poc_fr_bus = int(self.Case_Settings['Settings']['poc_fr_bus'])
        poc_to_bus = int(self.Case_Settings['Settings']['poc_to_bus'])
        fr_to_line_id = str(self.Case_Settings['Settings']['fr_to_line_id'])
        
        psspy.voltage_channel([self.chani,-1,-1,poc_bus],'POC_Voltage') 
        self.chani += 1
        psspy.branch_p_and_q_channel([self.chani,-1, -1, poc_fr_bus,poc_to_bus], fr_to_line_id, ['P_POC','Q_POC'])  
        self.chani += 2
        psspy.bus_frequency_channel([self.chani,poc_bus],'Sys Freq Deviation_POC') 
        self.chani += 1
        psspy.voltage_and_angle_channel([self.chani, -1, -1, poc_bus], ['POC_Angle_Bus_V', 'POC_Angle'])
        self.chani += 2
        self.LOG.write('    Setup PQV, Frequency and Angle Channels Using POC Bus, From Bus, and To Bus: '+str(poc_bus)+', '+str(poc_fr_bus)+', '+str(poc_to_bus))
        
        #Setup Grid Channels--------------- 
        infinite_bus = int(self.Case_Settings['Settings']['infinite_bus'])
        
        psspy.voltage_channel([self.chani,-1,-1,infinite_bus],'Grid_Voltage') 
        self.chani += 1
        psspy.bus_frequency_channel([self.chani,infinite_bus],'Sys Freq Deviation_Grid') 
        self.chani += 1
        self.LOG.write('    Setup Voltage and Frequency Channels Using Infinite Bus: '+str(infinite_bus))
        
        self.LOG.write('    Channel Setup Complete')
        
    def Run_Study(self):
        self.LOG.write('Running Dynamic Study:')
        
        #Grab Key Parameters---------------
        fault_durations = self.Study_Config[str(self.Study_Number)]['fault_durations'].replace(' ','').split('],')
        fault_durations = [dur.replace(']','').replace('[','').split(',') for dur in fault_durations]
        fault_waits = self.Study_Config[str(self.Study_Number)]['fault_waits'].replace(' ','')
        fault_waits = fault_waits.split(',')
        fault_type = self.Study_Config[str(self.Study_Number)]['fault_type']
        zf_fractions = self.Study_Config[str(self.Study_Number)]['zf_fractions'].replace(' ','').split('],')
        zf_fractions = [fract.replace(']','').replace('[','').split(',') for fract in zf_fractions]
        flt_time = float(self.Study_Config[str(self.Study_Number)]['flt_time'])
        run_time = float(self.Study_Config[str(self.Study_Number)]['run_time'])
        ini_time = float(self.Case_Settings['Settings']['additional_initialise_time'])
        
        rs = float(self.Case_Settings['Settings']['rs'])
        xs = float(self.Case_Settings['Settings']['xs'])
        flt_bus_1 = int(self.Case_Settings['Settings']['flt_bus_1'])
        flt_bus_2 = int(self.Case_Settings['Settings']['flt_bus_2'])
        flt_bus_3 = int(self.Case_Settings['Settings']['flt_bus_3'])
        flt_line_1_2_id = str(self.Case_Settings['Settings']['flt_line_1_2_id'])
        flt_line_2_3_id = str(self.Case_Settings['Settings']['flt_line_2_3_id'])
        
        #Creating Randomized MFRT Combination---------------
        num_of_durations = 0
        for entry in fault_durations: num_of_durations += int(entry[0])
        num_of_fractions = 0
        for entry in zf_fractions: num_of_fractions += int(entry[0])
        
        if not (num_of_fractions == num_of_durations == len(fault_waits)):
            self.LOG.write('    A Different Number of Fault Durations, Fault Fractions, and Fault Wait Times Have Been Defined'); return True
            
        fault_durations_list = []
        zf_fractions_list = []
        
        for entry in fault_durations:
            for indx in range(int(entry[0])): fault_durations_list.append(float(entry[1]))
        
        for entry in zf_fractions:
            for indx in range(int(entry[0])): zf_fractions_list.append(float(entry[1]))
                
        # MFRT_Combos = []
        # for indx in range(num_of_durations):
            # dur_indx = random.randint(0, len(fault_durations_list)-1)
            # fract_indx = random.randint(0, len(fault_durations_list)-1)
            # wait_indx = random.randint(0, len(fault_durations_list)-1)
            # MFRT_Combos.append({'fault_duration': fault_durations_list[dur_indx], 'zf_fraction': zf_fractions_list[fract_indx], 'fault_wait': fault_waits[wait_indx]})
            # fault_durations_list.pop(dur_indx)
            # zf_fractions_list.pop(fract_indx)
            # fault_waits.pop(wait_indx)
            
        #NSPI: make list sequential vs randomized
        MFRT_Combos = []
        for indx in range(num_of_durations):
            MFRT_Combos.append({
                'fault_duration': fault_durations_list[indx],
                'zf_fraction': zf_fractions_list[indx],
                'fault_wait': fault_waits[indx]
            })
        
        #Create Record of Applied Disturbances---------------
        self.MFRT_log = os.path.join(self.Outputs, str(self.Study_Number)+'_MFRT_Log.txt')
        mF = open(self.MFRT_log, 'w')
        mF.write('zf_fraction, fault_duration, fault_wait\n')
        for MFRT_Combo in MFRT_Combos:
            mF.write(str(MFRT_Combo['zf_fraction'])+', '+str(MFRT_Combo['fault_duration'])+', '+str(MFRT_Combo['fault_wait']+'\n'))
        mF.close()
            
        #Build OUT File and Run to Fault Time---------------
        self.LOG.write('    Beginning Dynamic Run of '+str(run_time)+'s + Additional Initialisation Time of '+str(ini_time)+'s')
        psspy.strt(0,self.OutFile)
        flt_time = ini_time+flt_time        
        psspy.run(0,flt_time,1,1,0) 
        
        #Apply MFRT Events---------------
        for MFRT_Combo in MFRT_Combos:
            zf_fraction =float( MFRT_Combo['zf_fraction'])
            fault_duration = float(MFRT_Combo['fault_duration'])
            fault_wait = float(MFRT_Combo['fault_wait'])
        
            #Apply Fault---
            if fault_type == '3PHG': ierr = psspy.dist_branch_fault(flt_bus_2, flt_bus_1, flt_line_1_2_id, 3, self.bus_KV, [rs*zf_fraction,xs*zf_fraction])
            self.LOG.write('    Applied '+str(fault_type)+' Fault at Bus '+str(flt_bus_2)+' Using Fault Impedance of R='+str(rs*zf_fraction)+', X='+str(xs*zf_fraction)+' at '+str(flt_time)+'s')
            
            #Continue Run to Fault Clearance Time---
            psspy.run(0, flt_time+fault_duration,1,1,0)
            
            #Clear Fault---
            if fault_type == '3PHG': ierr = psspy.dist_clear_fault()
            self.LOG.write('    Cleared Fault at '+str(flt_time+fault_duration)+'s')
            
            #Wait Before Applying Next Fault---
            psspy.run(0, flt_time+fault_duration+fault_wait,1,1,0)
            flt_time = flt_time+fault_duration+fault_wait
            
        #Finish Run---------------
        psspy.run(0, ini_time+run_time,1,1,0)   
        self.LOG.write('    Run Complete')
        
        return False

    def crtplt(self, outpath=None, show=True, outvrsn=0):

        import subprocess

        python_version = "-3.11" #Plotting requires a 64-bit version of python 3 installed. If unsure, check cmd with py -0p
        scriptPath = os.path.dirname(os.path.abspath(__file__))
        script_to_run = "crtplt.py"
        
        # Copy crtplt script into working directory
        copyfile(os.path.join(scriptPath,script_to_run), os.path.join(self.Outputs,script_to_run))
        
        try:
            # Run subprocess for plotting. Avoid using 32-bit versions due to dyntool errors with 32-bit version of Python 3.7
            result = subprocess.run(["py", python_version, script_to_run], capture_output=True, text=True)
            print(result.stdout)
            print(result.stderr)
            if result.returncode != 0:
                print("Plotting from outfile failed.\n")
                sys.exit(5)
        except:
            raise 
    
if __name__ == '__main__':
    
    Master()
    
    
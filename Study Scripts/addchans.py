# addchans.py
#
#

import glob, os, sys

import psse35
import dyntools
import psspy

psspy.throwPsseExceptions = True

# ---- Start of addChans() ----------------------------------------------------
# ---- Start of addChans() ----------------------------------------------------

# ---- Start of addChans() ----------------------------------------------------
def addChans(Case_Settings, LOG, chani):
    LOG.write("Entering addchans.addChans()")
    LOG.write('Setting Up Output Channels:')
    
    #Pull Machine Data---------------
    machine_buses = Case_Settings['Settings']['machine_buses'].split(',')
    machine_ids = Case_Settings['Settings']['machine_ids'].split(',')
    #Setup Machine Channels---------------
    for indx, machine_bus in enumerate(machine_buses):
        ierr = psspy.machine_array_channel([chani,4,int(machine_bus)],str(machine_ids[indx]).strip(),'Voltage_'+str(machine_bus)+'_'+str(machine_ids[indx]))
        chani += 1
        psspy.machine_array_channel([chani,2,int(machine_bus)],str(machine_ids[indx]).strip(),'Pelec_'+str(machine_bus)+'_'+str(machine_ids[indx]))
        chani += 1
        psspy.machine_array_channel([chani,3,int(machine_bus)],str(machine_ids[indx]).strip(),'Qelec_'+str(machine_bus)+'_'+str(machine_ids[indx]))
        chani += 1
        LOG.write('    Setup PQV Channels for Machine at Bus '+str(machine_bus)+', ID '+str(machine_ids[indx]))
    
    #Setup User Defining VAR Channels---------------
    VAR_Channels = Case_Settings['Settings']['var_channels'].replace(' ','')
    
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

            ierr = psspy.var_channel([chani, L+int(Channel[3])], str(Channel[4]))
            chani += 1
            LOG.write('    Setup VAR Channel L+'+str(int(Channel[3]))+' for Machine '+str(Channel[2])+' Model at Bus '+str(Channel[0])+', ID '+str(Channel[1]))

    #Setup POC Channels---------------  
    poc_bus = int(Case_Settings['Settings']['poc_bus'])
    poc_fr_bus = int(Case_Settings['Settings']['poc_fr_bus'])
    poc_to_bus = int(Case_Settings['Settings']['poc_to_bus'])
    fr_to_line_id = str(Case_Settings['Settings']['fr_to_line_id'])
    
    psspy.voltage_channel([chani,-1,-1,poc_bus],'POC_Voltage') 
    chani += 1
    psspy.branch_p_and_q_channel([chani,-1, -1, poc_fr_bus,poc_to_bus], fr_to_line_id, ['poc_mw','poc_mvar'])  
    chani += 2
    psspy.bus_frequency_channel([chani,poc_bus],'Sys Freq Deviation_POC') 
    chani += 1
    psspy.voltage_and_angle_channel([chani, -1, -1, poc_bus], ['POC_Angle_Bus_V', 'POC_Angle'])
    chani += 2
    LOG.write('    Setup PQV, Frequency and Angle Channels Using POC Bus, From Bus, and To Bus: '+str(poc_bus)+', '+str(poc_fr_bus)+', '+str(poc_to_bus))

    #Setup POI Channels--------------- 
    poi_bus = int(Case_Settings['Settings']['poi_bus'])
    poc_fr_bus      = int(Case_Settings['Settings']['poc_fr_bus'])
    poc_to_bus      = int(Case_Settings['Settings']['poc_to_bus'])
    fr_to_line_id   = str(Case_Settings['Settings']['fr_to_line_id'])
    
    psspy.voltage_channel([chani,-1,-1,poi_bus],'POI_Voltage') 
    chani += 1
    psspy.bus_frequency_channel([chani,poi_bus],'Sys Freq Deviation_POI') 
    chani += 1
    LOG.write('    Setup Voltage and Frequency Channels Using POI Bus: '+str(poi_bus))
    
    LOG.write('    PQ buses: '+str(poc_fr_bus)+', '+str(poc_to_bus)+', '+fr_to_line_id)
    # Add active and reactive power flows for POC/POI (used for PSCAD benchmarking)
    ierr = psspy.branch_p_and_q_channel(status4 = poc_fr_bus,       # from bus
                                        status5 = poc_to_bus,       # to bus
                                        id      = fr_to_line_id,    # ckt id
                                        ident1  = "poi_mw",
                                        ident2	= "poi_mvar"
                                        )
    chani += 2
    
    #Setup Grid Channels--------------- 
    infinite_bus = int(Case_Settings['Settings']['infinite_bus'])
    
    psspy.voltage_channel([chani,-1,-1,infinite_bus],'Grid_Voltage') 
    chani += 1
    psspy.bus_frequency_channel([chani,infinite_bus],'Sys Freq Deviation_Grid') 
    chani += 1
    LOG.write('    Setup Voltage and Frequency Channels Using Infinite Bus: '+str(infinite_bus))
    
    LOG.write('    Channel Setup Complete')
    
    return chani
# ---- End of   addChans() ----------------------------------------------------
### Importing psspy ###
import psse3506
import psspy
import dyntools
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os,sys
WorkingFolder = r"""C:\Users\jinzhou\Documents\Working Folder\AA_projects\NS\MQT-for-PSSE-IR697\MQT-for-PSSE-697""" 
#------------------------------------------------------------------------------
from datetime import datetime
now = datetime.now()
myDate = now.strftime("%d/%m/%Y %H:%M:%S")
#------------------------------------------------------------------------------
# Enter the project list by the user
# --------------{SAV File                                : [dyr File                             , [dll Files     ]],   }
myProjectList = { """CS_547_105V_Base_updated.sav"""     : ["""CS_547_105V_Base_Generic.dyr"""   , [              ]],
                  """CS_547_105V_Base_user_updated.sav""": ["""CS_547_105V_Base_user.dyr"""      , ['SMAGF_G304_355_IVF191.dll',  'SMAHYCF_G20_355_IVF191.dll',   'SMASC_G189_355_IVF190.dll']],
                  """CS_547_105V_GFM_user_updated.sav""" : ["""CS_547_105V_GFM_user.dyr"""       , ['SMAGF_G304_355_IVF191.dll',  'SMAHYCF_G20_355_IVF191.dll',   'SMASC_G189_355_IVF190.dll']],
                  }
# Enter the bus number by the user
GridBus = 90000
POIBus  = 85000
GenBus  = 5500
IRName  ='IR697'
#------------------------------------------------------------------------------
# Plot Line Styles
LineStyles =[
    ['black','-'],
    ['red',':'],
    ['blue','--'],
    ]
#------------------------------ Creating a folder for results -----------------
def createFolder(MyDirectory):
    try:
        if not os.path.exists(MyDirectory):
            os.makedirs(MyDirectory)
    except OSError:
        print ('Error: Creating directory. ' +  MyDirectory)

#------------------------------ Checking the range of yaxis -----------------
def yrange(myTestTitle, labelY, y):
    if myTestTitle.find('0001')<0: 
        if 'Voltage' in labelY:
            ymax= np.max(y)*1.05
            ymin = np.min(y)*0.95
        elif  'Frequency' in labelY:
            Delta = abs(np.max(y) - np.min(y))
            if Delta>=0.0 and Delta <1.0:
                ymax = np.max(y) +  1.5 
                ymin = np.min(y) -  1.5 
            elif Delta>=1.0 and Delta <2.0:
                ymax = np.max(y) + Delta * 1.5  
                ymin = np.min(y) - Delta * 1.5 
            elif Delta>=2.0 and Delta <3.0:
                ymax = np.max(y) + Delta * 0.9  
                ymin = np.min(y) - Delta * 0.9 
            elif Delta>=3.0 and Delta <4.0:
                ymax = np.max(y) + Delta * 0.8  
                ymin = np.min(y) - Delta * 0.8
            else:
                ymax = np.max(y) + Delta * 0.5  
                ymin = np.min(y) - Delta * 0.5  
        elif 'Power' in labelY:
              Delta = abs(np.max(y) - np.min(y))
              if Delta>=0.0 and Delta <1.0:
                  ymax = np.max(y) +  1.5 
                  ymin = np.min(y) -  1.5 
              elif Delta>=1.0 and Delta <2.0:
                  ymax = np.max(y) + Delta * 1.5  
                  ymin = np.min(y) - Delta * 1.5 
              elif Delta>=2.0 and Delta <3.0:
                  ymax = np.max(y) + Delta * 0.9  
                  ymin = np.min(y) - Delta * 0.9 
              elif Delta>=3.0 and Delta <4.0:
                  ymax = np.max(y) + Delta * 0.8  
                  ymin = np.min(y) - Delta * 0.8 
              elif Delta>=4.0 and Delta <5.0:
                  ymax = np.max(y) + Delta * 0.7 
                  ymin = np.min(y) - Delta * 0.7 
              elif Delta>=5.0 and Delta <6.0: 
                  ymax = np.max(y) + Delta * 0.6  
                  ymin = np.min(y) - Delta * 0.6                      
              elif Delta>=6.0 and Delta <7.0: 
                  ymax = np.max(y) + Delta * 0.5  
                  ymin = np.min(y) - Delta * 0.5 
              elif Delta>=7.0 and Delta <8.0:
                  ymax = np.max(y) + Delta * 0.4  
                  ymin = np.min(y) - Delta * 0.4    
              elif Delta>=8.0:
                  ymax = np.max(y) + Delta * 0.3 
                  ymin = np.min(y) - Delta * 0.3                       
                  
    else:
        if 'Voltage' in labelY:
            ymax= np.max(y)*1.01
            ymin = np.min(y)*0.99
        elif  'Frequency' in labelY:
            ymax = 60.1
            ymin = 59.9              
        elif 'Power' in labelY:
            ymax = np.max(y) +  0.05
            ymin = np.min(y) -  0.05

    return ymax,ymin


def yrange_mul(myTestTitle, labelY, y):
    ymax,ymin = yrange(myTestTitle, labelY, y[0])
    for i in range(1,len(y)):
        if len(y[i])!=0:
            ymax2,ymin2 = yrange(myTestTitle, labelY, y[i])
            ymax = max(ymax, ymax2)
            ymin = min(ymin, ymin2)
            
    Delta = ymax-ymin
    ymax = ymax + Delta*0.2
    ymin = ymin - Delta*0.2
    return ymax,ymin

#------------------------------ Creating plot from one output file -----------------
def subplot_onecase(myoutFile, IRName, myTestTitle,style,labelName,fig, axes,x_list,y_list):
    
    chnfobj = dyntools.CHNF(myoutFile)#, outvrsn = 0)
    short_title, chanid, chandata = chnfobj.get_data()
    allChIds = chanid;
    x = chandata['time']
    x_list.append(x)

    #-------------------- Plot MW ---------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "PELEC" in allChIds[pltID] and str(GenBus) in allChIds[pltID] and 'TO' not in allChIds[pltID]:
            find = 1
            break
    if find == 1:
        y = chandata[pltID]
        yarr = 100 * np.array(y)
        yarr = yarr.round(decimals=5)
        if '1_'+IRName+'_Generator Active Power (MW)' not in y_list.keys():
            y_list['1_'+IRName+'_Generator Active Power (MW)']=[]
        y_list['1_'+IRName+'_Generator Active Power (MW)'].append(yarr)
        axes[0,0].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)


    #-------------------- Plot MVAr ---------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "QELEC" in allChIds[pltID] and str(GenBus) in allChIds[pltID] and 'TO' not in allChIds[pltID]:
            find = 1
            break

    if find == 1:
        y = chandata[pltID]
        yarr = 100 * np.array(y)
        yarr = yarr.round(decimals=5)
        if '2_'+IRName+'_Generator Reactive Power (MVAr)' not in y_list.keys():
            y_list['2_'+IRName+'_Generator Reactive Power (MVAr)']=[]
        y_list['2_'+IRName+'_Generator Reactive Power (MVAr)'].append(yarr)
        axes[0,1].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)


    #-------------------- Plot Vt ---------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "VOLTAGE" in allChIds[pltID] and str(GenBus) in allChIds[pltID]:
            find = 1
            break

    if find == 1:
        y = chandata[pltID]
        yarr = np.array(y)
        yarr = yarr.round(decimals=5)
        if '3_'+IRName+'_Terminal Voltage (p.u.)' not in y_list.keys():
            y_list['3_'+IRName+'_Terminal Voltage (p.u.)']=[]
        y_list['3_'+IRName+'_Terminal Voltage (p.u.)'].append(yarr)
        axes[1,0].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)

    #-------------------- Plot V_PCC ---------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "POC_VOLTAGE" in allChIds[pltID]:
            find = 1
            break

    if find == 1:
        y = chandata[pltID]
        yarr = np.array(y)
        yarr = yarr.round(decimals=5)
        if '4_POC Voltage (p.u.)' not in y_list.keys():
            y_list['4_POC Voltage (p.u.)']=[]
        y_list['4_POC Voltage (p.u.)'].append(yarr)
        axes[1,1].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)

    if myTestTitle.startswith('07',0,2):
        find = 0
        for pltID in range(1,len(chanid)):
            if "VREF" in allChIds[pltID]:
                find = 1
                break

        if find == 1:
            y = chandata[pltID]
            yarr = np.array(y)
            yarr = yarr.round(decimals=5)
            if '4_POC Voltage (p.u.)' not in y_list.keys():
                y_list['4_POC Voltage (p.u.)']=[]
            y_list['4_POC Voltage (p.u.)'].append(yarr)
            axes[1,1].plot(x,yarr,color = 'blue', linestyle = '--', label='Voltage Setpoint', linewidth = 0.5)

    #-------------------- Plot Freq-inf & V-inf -------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "GRID_VOLTAGE" in allChIds[pltID]:
            find = 1
            break

    if find == 1:
        y = chandata[pltID]
        yarr = np.array(y)
        yarr = yarr.round(decimals=5)
        if '5_Inf. Bus Voltage (p.u.)' not in y_list.keys():
            y_list['5_Inf. Bus Voltage (p.u.)']=[]
        y_list['5_Inf. Bus Voltage (p.u.)'].append(yarr)
        axes[2,0].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)

    #
    
    find = 0
    for pltID in range(1,len(chanid)):
        if "FREQ DEVIATION_GRID" in allChIds[pltID]:
            find = 1
            break

    if find == 1:
        y = chandata[pltID]
        yarr = 60 * np.array(y) + 60
        yarr = yarr.round(decimals=5)
        if '6_Inf. Bus Frequency (Hz)' not in y_list.keys():
            y_list['6_Inf. Bus Frequency (Hz)']=[]
        y_list['6_Inf. Bus Frequency (Hz)'].append(yarr)
        axes[2,1].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)

    #-------------------- Plot Pgrid -------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "P_POC" in allChIds[pltID]:
            find = 1
            break
        
    if find == 1:
        y = chandata[pltID]
        yarr = np.array(y)
        yarr = yarr.round(decimals=5)
        if '7_Grid Active Power (MW)' not in y_list.keys():
            y_list['7_Grid Active Power (MW)']=[]
        y_list['7_Grid Active Power (MW)'].append(yarr)
        axes[3,0].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)

    #-------------------- Plot Qgrid -------------------------------------------
    find = 0
    for pltID in range(1,len(chanid)):
        if "Q_POC" in allChIds[pltID]:
            find = 1
            break
        
    if find == 1:
        y = chandata[pltID]
        yarr = np.array(y)
        yarr = yarr.round(decimals=5)
        if '8_Grid Reactive Power (MVAr)' not in y_list.keys():
            y_list['8_Grid Reactive Power (MVAr)']=[]
        y_list['8_Grid Reactive Power (MVAr)'].append(yarr)
        axes[3,1].plot(x,yarr,color = style[0], linestyle = style[1], label=labelName, linewidth = 1.7)


    #return fig,axes,x_list,y_list
        
    
#------------------------------- Plotting the results -------------------------
def createPlots(output1,output2,output3,IRName,myplotsPath,LineStyles,Mylegend,subtitle):

    if output1.find('.out')<0:
        print("Input Error: .out File is expected!")
    else:
        x_list= []
        y_list= {}
        myTestTitle = output1[0:-4].split('\\')[-1].split('__')[0].replace('Output_','')+'---'+IRName
        if output2.find('.out')<0:
            myTestTitle = myTestTitle + ' ' +Mylegend[0]
            
            #----------------------------------------------------------------------
            #plt.style.use("seaborn-whitegrid")
            fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(16,20))
            #----------------------------------------------------------------------------------------------------------   
            subplot_onecase(output1, IRName, myTestTitle,LineStyles[0],Mylegend[0],fig, axes, x_list,y_list)

        elif output3.find('.out')<0:
            myTestTitle = myTestTitle + ' ' +Mylegend[0] + ' vs '+ Mylegend[1]
            
            #----------------------------------------------------------------------
            #plt.style.use("seaborn-whitegrid")
            fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(16,20))
            #----------------------------------------------------------------------------------------------------------   
            subplot_onecase(output1, IRName, myTestTitle,LineStyles[0],Mylegend[0],fig, axes, x_list,y_list)
            subplot_onecase(output2, IRName, myTestTitle,LineStyles[1],Mylegend[1],fig, axes, x_list,y_list)

        else:
            myTestTitle = myTestTitle + ' ' +Mylegend[0] + ' vs ' + Mylegend[1] + ' vs ' + Mylegend[2]
            
            #----------------------------------------------------------------------
            #plt.style.use("seaborn-whitegrid")
            fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(16,20))
            #----------------------------------------------------------------------------------------------------------   
            subplot_onecase(output1, IRName, myTestTitle,LineStyles[0],Mylegend[0],fig, axes, x_list,y_list)
            subplot_onecase(output2, IRName, myTestTitle,LineStyles[1],Mylegend[1],fig, axes, x_list,y_list)
            subplot_onecase(output3, IRName, myTestTitle,LineStyles[2],Mylegend[2],fig, axes, x_list,y_list)



        #--------------------------------------------------------------------------
        # Plot Clean Up
        #--------------------------------------------------------------------------
        tmax = 9999
        for element in x_list:
            if max(element)<tmax:
                tmax= max(element)              

        #--------------------------------------------------------------------------
        for element in y_list.keys():
            i=int(element[0])-1
            row = int(i/2)
            col = i%2

            axes[row,col].set_xlim(0,tmax)
            axes[row,col].set_xlabel("Time (second)", fontsize = 12)

            ymax,ymin = yrange_mul(myTestTitle, element, y_list[element])
            axes[row,col].set_ylim(ymin,ymax)
            axes[row,col].set_ylabel(element, fontsize = 12)
            axes[row,col].minorticks_on()
            axes[row,col].grid(which='major', linestyle='-.', linewidth=0.5 , color='black')
            axes[row,col].grid(which='minor', linestyle='-.', linewidth=0.4 , color='lightgrey')

        
        fig.suptitle(myTestTitle , fontsize = 18)
        fig.text(0.5, 0.956, subtitle, ha='center', fontsize=16)
        handles, labels = axes[1,1].get_legend_handles_labels()
        unique = [(h, l) for i, (h, l) in enumerate(zip(handles, labels)) if l not in labels[:i]]
        for i, (h, l) in enumerate(zip(handles, labels)):
            if l=='Voltage Setpoint':
                unique.append((h,l))
                unique.remove((h,l))
                break
            
        fig.legend(*zip(*unique), fontsize= 12, edgecolor='black', frameon=True, shadow=True, loc='upper center',bbox_to_anchor=(0.1,0.05, 0.83,0.9), mode = 'expand', borderaxespad=0, ncol=len(unique))
        fig.tight_layout(rect=[0.05, 0.05, 0.95, 0.95])
        fig.savefig(myplotsPath + "\\"+myTestTitle+'.pdf')
        plt.close()
                



# MAIN ------------------------------------------------------------------------
#----------------------  Working folder where we put all projects folders -----
if os.getcwd() != WorkingFolder:
   os.chdir(WorkingFolder)
#------------------------------------------------------------------------------
#------------------------------------------------------------------------------

#--------------------------- Plots features -----------------------------------
Key_Dict = {'Generic Model_Pmax=50MW': ['Outputs_Generic_50Pmax'     ,[]],
            #'Generic Model_Pmax=51MW': ['Outputs_Generic_51Pmax'     ,[]],
            #'UDM GFL_Pmax=50MW'      : ['Outputs_GFL_50Pmax'         ,[]],
            #'UDM GFL_Pmax=51MW'      : ['Outputs_GFL_51Pmax'         ,[]],
            'UDM GFM_Pmax=50MW'      : ['Outputs_GFM_50Pmax'         ,[]],
            #'UDM GFM_Pmax=51MW'      : ['Outputs_GFM_51Pmax'         ,[]],
            }

myplotsPath = WorkingFolder + r"""\myPlots"""
createFolder(myplotsPath)

try:
    df = pd.read_excel(myplotsPath+'\\IR697_MQT_Result_Summary.xlsx', usecols='B:G',dtype=str)
except:
    subtitle=''
    print('Spreadsheet with study details does not exist. Subtitle will not be included!')

outFiles=[]
for element in Key_Dict.keys():
    myresultsPath = WorkingFolder + "\\" + Key_Dict[element][0] + "\\_AllOUTs"
    files=os.listdir(myresultsPath)
    
    for fx in files:
        if fx.endswith('.out'):
            outFiles.append(myresultsPath+'\\'+fx)

for element in outFiles:
    for key in Key_Dict.keys():        
        if element.split('\\')[-3].strip()==Key_Dict[key][0]:
            Key_Dict[key][1].append(element)
            
### Pmax=50MW vs Pmax=51MW
##Pmax1=[]
##
##for element in Key_Dict.keys():
##    if element.find('50MW')>=0:
##        Pmax1.append(element)
##
##for element in Pmax1:        
##    for output1 in Key_Dict[element][1]:
##        testName = output1.split('\\')[-1].strip()
##        find = 0 
##        for output2 in Key_Dict[element.replace('50MW','51MW')][1]:
##            if output2.split('\\')[-1].strip()==testName:
##                find=1
##                break
##        if find == 0:
##            print('Missing .out file for ' + Key_Dict[element.replace('50MW','51MW')][0] + ' case!')
##            break
##
##        myplotsPath_sub = myplotsPath + "\\" + element+'_'+element.replace('50MW','51MW')
##        createFolder(myplotsPath_sub)
##        createPlots(output1,output2,'',IRName, myplotsPath_sub,LineStyles,[element,element.replace('50MW','51MW')])

### Single output
##for output1 in Key_Dict['Generic Model'][1]:
##    createPlots(output1,'','',IRName, myplotsPath,LineStyles,['Generic Model'])
##for output1 in Key_Dict['UDM GFL'][1]:
##    createPlots(output1,'','',IRName, myplotsPath,LineStyles,['UDM GFL'])
##for output1 in Key_Dict['UDM GFM'][1]:
##    createPlots(output1,'','',IRName, myplotsPath,LineStyles,['UDM GFM'])
##
# Two outputs
# Generic vs GFM
for output1 in Key_Dict['Generic Model_Pmax=50MW'][1]:
    testName = output1.split('\\')[-1].strip()
    try:
        filtered_row = df[df['Test Number'] == testName[0:-4]]
        subtitle = filtered_row.iloc[0,1]+' --- SCR='+filtered_row.iloc[0,2]+'  X/R ratio='+filtered_row.iloc[0,3]+'   P0='+filtered_row.iloc[0,4]+'   '+filtered_row.iloc[0,5]
    except:
        subtitle = ''
        print(testName[0:-4]+' cannot be found in spreadsheet of study details. Subtitle will not be included!')
    find = 0 
    for output2 in Key_Dict['UDM GFM_Pmax=50MW'][1]:
        if output2.split('\\')[-1].strip()==testName:
            find=1
            break
    if find == 0:
        print('Missing .out file for ' + Key_Dict['UDM GFM_Pmax=50MW'][0] + ' case!')
        break

    myplotsPath_sub = myplotsPath + "\\" + 'Generic Model-UDM GFM'
    createFolder(myplotsPath_sub)
    createPlots(output1,output2,'',IRName, myplotsPath_sub,LineStyles,['Generic Model','UDM GFM'],subtitle)

##
### Three outputs            
##for output1 in Key_Dict['Generic Model_Pmax=50MW'][1]:
##    testName = output1.split('\\')[-1].strip()
##    find = 0 
##    for output2 in Key_Dict['UDM GFL_Pmax=50MW'][1]:
##        if output2.split('\\')[-1].strip()==testName:
##            find=1
##            break
##    if find == 0:
##        print('Missing .out file for ' + Key_Dict['UDM GFL_Pmax=50MW'][0] + ' case!')
##        break
##
##    find = 0 
##    for output3 in Key_Dict['UDM GFM_Pmax=50MW'][1]:
##        if output3.split('\\')[-1].strip()==testName:
##            find=1
##            break
##    if find == 0:
##        print('Missing .out file for ' + Key_Dict['UDM GFM_Pmax=50MW'][0] + ' case!')
##        break
##
##    myplotsPath_sub = myplotsPath + "\\" + 'Generic Model_Pmax=50MW_UDM GFL_Pmax=50MW_UDM GFM_Pmax=50MW'
##    createFolder(myplotsPath_sub)
##    createPlots(output1,output2,output3,IRName, myplotsPath_sub,LineStyles,['Generic Model_Pmax=50MW','UDM GFL_Pmax=50MW','UDM GFM_Pmax=50MW'])
    


    
    

    

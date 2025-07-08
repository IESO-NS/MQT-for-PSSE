# comparison_plotter_MQT.py
#
# Used to plot two outfiles of the same name against each other on commons plots for direct comparison
# Ensure working directory has two subfolders with the outfiles to be compared, titled UDM and SLM
#
# r0 | June, 2025 | Initial script
# r1 | June 10, 2025 | Added channel selector for MQT channels. Adjusted the grid to two pages of 2 x 2
# r2 | July 8, 2025 | Added function for fixed y-axis scales depending on type of plot (f, p, q, v)
#

#Define the plot grid per page
num_row = 2
num_col = 2

#Define the outfile directories to compare
directory1 = 'SLM'  # Directory for the STANDARD LIBRARY MODEL outfiles
directory2 = 'UDM'  # Directory for the USER DEFINED MODEL outfiles

#Define the extra channels to plot (Generator bus P, Q, V will always be plotted by default)
extra_channels_to_plot = [
'SYS FREQ DEVIATION_GRID',
'POC_VOLTAGE',
'P_POC',
'Q_POC',
'SYS FREQ DEVIATION',
'SYS FREQ DEVIATION_POC', #in the 42xx tests, the above channel is named as such
# 'POC_ANGLE_BUS_V',
# 'POC_ANGLE',
# 'GRID_VOLTAGE',
]

#Choose a plot to force onto the first page (along with Gen Bus V, P, Q)
target_channel_name = 'SYS FREQ DEVIATION_GRID'

#Define the y-axis range. Comment out a line to use auto-adjusting y-axis.
# f_scale = [57.0, 63.0]
# p_scale = [-50, 200]
# q_scale = [-250, 250]
# v_scale = [0.0, 1.5]

p_keywords = ['PELEC', 'PREF']
q_keywords = ['QELEC', 'QREF']
v_keywords = ['VOLTAGE']
f_keywords = ['FREQ']

p_multiplier = 100.0
q_multiplier = 100.0


import glob
import os
import psse35
import dyntools
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

def extract_xy(outfile, channel_key):
    chnfobj = dyntools.CHNF(outfile, outvrsn=0)
    title, channels, data = chnfobj.get_data()
    x = data['time']
    y = data.get(channel_key, None)
    return x, y

def plot_two_traces(ax, x1, y1, x2, y2, title, ylabel, filename, channel_key):
    if any(keyword.lower() in title.lower() for keyword in f_keywords) and 'f_scale' in globals():
    # if 'FREQ' in title:
        new_y1 = [60*(item + 1) for item in y1]
        new_y2 = [60*(item + 1) for item in y2]
        ax.plot(x1, new_y1, label=f'{filename} ({directory1})')
        ax.plot(x2, new_y2, label=f'{filename} ({directory2})')
        # ax.set_ylim(57,63)
        ax.set_ylim(f_scale[0],f_scale[1])
        title = title.replace("DEVIATION", "")
    
    elif any(keyword.lower() in title.lower() for keyword in p_keywords) and 'p_scale' in globals():                
        new_y1 = [p_multiplier*item for item in y1]
        new_y2 = [p_multiplier*item for item in y2]
        ax.plot(x1, new_y1, label=f'{filename} ({directory1})')
        ax.plot(x2, new_y2, label=f'{filename} ({directory2})')
        ax.set_ylim(p_scale[0],p_scale[1])
        
    elif any(keyword.lower() in title.lower() for keyword in q_keywords) and 'q_scale' in globals():                
        new_y1 = [q_multiplier*item for item in y1]
        new_y2 = [q_multiplier*item for item in y2]
        ax.plot(x1, new_y1, label=f'{filename} ({directory1})')
        ax.plot(x2, new_y2, label=f'{filename} ({directory2})')
        ax.set_ylim(q_scale[0],q_scale[1])

    elif any(keyword.lower() in title.lower() for keyword in v_keywords) and 'v_scale' in globals():                
        ax.plot(x1, y1, label=f'{filename} ({directory1})')
        ax.plot(x2, y2, label=f'{filename} ({directory2})')
        ax.set_ylim(v_scale[0],v_scale[1])
        
    else:
        ax.plot(x1, y1, label=f'{filename} ({directory1})')
        ax.plot(x2, y2, label=f'{filename} ({directory2})')
        
    ax.set_title(f'{title} (Channel {channel_key})')
    ax.set_xlabel('Time (s)')
    ax.set_ylabel(ylabel)
    ax.legend()
    ax.set_xlim(left=0)

def doOverlay(dir1='.', dir2='other_directory', rows=2, cols=2):
    outfiles1 = glob.glob(os.path.join(dir1, '*.out'))
    for outfile1 in outfiles1:
        print(f'Plotting: {outfile1}...')
        outfile2 = os.path.join(dir2, os.path.basename(outfile1))
        if not os.path.exists(outfile2):
            continue

        # Collect all channel overlays for this outfile pair
        chnfobj1 = dyntools.CHNF(outfile1, outvrsn=0)
        _, ch_id1 = chnfobj1.get_id()
        chnfobj2 = dyntools.CHNF(outfile2, outvrsn=0)
        all_plots = []
        
        # Subprocess to set the fourth plot on first page
        keys = list(ch_id1.keys())  # Convert keys to mutable list

        # Identify your target channel (modify these lines)
        target_key = next((k for k, name in ch_id1.items() if name == target_channel_name), None)

        # Reorder keys if target found
        if target_key and target_key in keys:
            keys.remove(target_key)
            keys.insert(4, target_key)  # Force as fourth plot (0-indexed position 3)

        for key in keys:
        # for key in ch_id1:
            # if key == 'time' or int(key) > 3:  # Skip time channel
                # continue
            channel_name = ch_id1[key]
            if key in [1,2,3] or channel_name in extra_channels_to_plot:
                x1, y1 = extract_xy(outfile1, key)
                x2, y2 = extract_xy(outfile2, key)
                if y1 is not None and y2 is not None:
                    all_plots.append((x1, y1, x2, y2, channel_name, 'Value', os.path.basename(outfile1), key))

        # Skip if no valid plots for this file
        if not all_plots:
            continue

        # Create a PDF for this outfile pair
        pdfname = f"{os.path.basename(outfile1)[:-4]}_overlays.pdf"
        with PdfPages(pdfname) as pdf:
            plots_per_page = rows * cols
            n_plots = len(all_plots)
            n_pages = (n_plots + plots_per_page - 1) // plots_per_page
            for page in range(n_pages):
                start = page * plots_per_page
                end = min((page + 1) * plots_per_page, n_plots)
                fig, axs = plt.subplots(rows, cols, figsize=(15, 10))
                axs = axs.flatten() if isinstance(axs, (list, np.ndarray)) else [axs]
                for idx, ax in enumerate(axs):
                    plot_idx = start + idx
                    if plot_idx < end:
                        x1, y1, x2, y2, title, ylabel, filename, key = all_plots[plot_idx]
                        plot_two_traces(ax, x1, y1, x2, y2, title, ylabel, filename, key)
                    else:
                        ax.axis('off')
                plt.tight_layout()
                pdf.savefig(fig, bbox_inches='tight')
                plt.close(fig)

if __name__ == '__main__':
    doOverlay(directory1, directory2, num_row, num_col)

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
    ax.plot(x1, y1, label=f'{filename} (UDM)')
    ax.plot(x2, y2, label=f'{filename} (SLM)')
    ax.set_title(f'{title} (Channel {channel_key})')
    ax.set_xlabel('Time (s)')
    ax.set_ylabel(ylabel)
    ax.legend()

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
        for key in ch_id1:
            if key == 'time':  # Skip time channel
                continue
            channel_name = ch_id1[key]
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
    dir1 = 'UDM'  # Directory for the USER DEFINED MODEL outfiles
    dir2 = 'SLM'  # Directory for the STANDARD LIBRARY MODEL outfiles
    doOverlay(dir1, dir2, rows=4, cols=3)  # Customize rows and cols

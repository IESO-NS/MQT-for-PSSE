import glob, os, sys

# psse_location = 'C:\\Program Files (x86)\\PTI\\PSSE34\\PSSBIN'
# psspy_location = 'C:\\Program Files (x86)\\PTI\\PSSE34\\PSSPY37'
# if 'psse' not in os.environ['PATH'].lower():
    # sys.path.append(psse_location)
    # os.environ['PATH'] += ';' + psse_location
# sys.path.insert(0,psspy_location)

import psse35
import dyntools

outpath=None
show=True
outvrsn=0

num_columns = 2      # Number of columns in the grid
num_rows = 4         # Number of rows in the grid (total plots per page = num_rows × num_columns)
plot_markers = True
orient = 'portait'

def doPlot():
    outfiles = glob.glob('*.out')

    for outfile in outfiles:

        chnfobj = dyntools.CHNF(outfile, outvrsn=outvrsn)
        chnfobj.set_plot_page_options(size='A3', orientation=orient)
        chnfobj.set_plot_markers('square', 'triangle_up', 'thin_diamond', 'plus', 'x',
                                 'circle', 'star', 'hexagon1')
        chnfobj.set_plot_line_styles('solid',)
        chnfobj.set_plot_line_colors('blue', 'red', 'black', 'green', 'cyan', 'magenta', 'darkblue', 
                                     'brown', 'gray', 'pink', 'purple', 'royalblue', 'violet')
        chnfobj.set_plot_legend_options(loc='upper right', borderpad=0.2, labelspacing=0.5, handlelength=1.5, 
                                        handletextpad=0.5, fontsize=4, frame=False)
        optnfmt  = {'rows':num_rows,'columns':num_columns,'dpi':600,'showttl':True, 'showoutfnam':True, 'showlogo':False,
                    'legendtype':1, 'addmarker':plot_markers, 'linewidth': 0.5,}

        # Get channel information
        sh_ttl, ch_id = chnfobj.get_id()
        
        # Plot each trace on its own plot without filtering by type
        optnchn = {}
        for i, key in enumerate(ch_id.keys()):
            if i==0:
                continue
            channel_name = ch_id[key]
            if 'freq' in channel_name.lower():
                # Frequency channel: plot (1+v)*60 and set yscale
                optnchn[i] = {
                    'chns': [key],
                    'title': channel_name,
                    'ylabel': 'Hz',
                    'yscale': [57, 63],
                }
                optnchn[i]['chns'].append('(1+v)*60')
            else:
                # All other channels
                optnchn[i] = {
                    'chns': [key],
                    'title': channel_name,
                    'ylabel': ''
                }
        
        # Define the plot file name and file format
        pltfile = str(outfile)[:-4]+'.pdf'
        
        figfiles = chnfobj.xyplots(optnchn, optnfmt, pltfile)
        chnfobj.plots_close()

if __name__ == '__main__':
    try:
        doPlot()
    except:
        raise
        sys.exit(1)
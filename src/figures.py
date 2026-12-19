# Public plotting entry point. The publication panels replace exploratory plots.
import runpy
if __name__=='__main__':
    runpy.run_module('rebuild_figures',run_name='__main__')

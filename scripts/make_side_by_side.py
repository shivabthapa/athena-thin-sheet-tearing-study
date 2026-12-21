#!/usr/bin/env python3
"""Create compact Jz+Az-contour / Vy comparisons by cropping verified 8-panel MP4s.

The source 8-panel encodes already contain the reconstructed Az contours on
both the Jz and Az axes. Crops retain their native axis labels, color scales,
and physical plot aspect. No simulation fields are reprocessed.
"""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/'assets/movies'
CASES={
 'Q1':('Q1_thin_sheet_8panel_flux.mp4',False),
 'Q2':('Q2_thin_sheet_noise_8panel_flux.mp4',False),
 'Q3':('Q3_driven_SP_8panel.mp4',False),
 'Q4':('Q4_stronger_seed_8panel_flux.mp4',False),
 'Q5':('Q5_thinner_sheet_8panel_flux.mp4',False),
 'Q6':('Q6_large_domain_8panel_flux.mp4',True),
 'Q7':('Q7_low_eta_8panel_flux_partial.mp4',False),
}
def run(args):
 p=subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
 if p.returncode: raise RuntimeError(p.stderr[-1600:])
selected=sys.argv[1:] or list(CASES)
for case in selected:
 filename,long_domain=CASES[case]
 src=MEDIA/filename; dst=MEDIA/f'{case}_Jz_Vy_side_by_side.mp4'
 if not src.is_file(): raise FileNotFoundError(src)
 # Native panel crops include each subplot title, axes, and its individual
 # colorbar. Q6 uses a separate landscape figure with a 4:1 map aspect.
 if long_domain:
  w,h,x=960,275,180; y1,y2=80,420; h2=220
 else:
  w,h,x=520,450,130; y1,y2=100,560; h2=h
 font="/usr/share/fonts/dejavu/DejaVuSans.ttf"
 def panel(y,title,ch):
  txt=f"{title}  |  t=%{{eif\\:n/10\\:d}}.%{{eif\\:mod(n\\,10)\\:d}}"
  return (f"crop={w}:{ch}:{x}:{y},pad=iw:{h+42}:0:42:white,"
          f"drawtext=fontfile='{font}':text='{txt}':x=10:y=8:fontsize=21:fontcolor=black")
 filt=(f"[0:v]{panel(y1,'Jz + Az flux contours',h)}[j];"
       f"[0:v]{panel(y2,'Outflow velocity Vy',h2)}[v];"
       "[j][v]hstack=inputs=2[out]")
 run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),
      '-filter_complex',filt,'-map','[out]','-an','-c:v','mpeg4','-q:v','4',
      '-pix_fmt','yuv420p','-movflags','+faststart',str(dst)])
 print(f'{case}\t{dst.name}\t{dst.stat().st_size}')

#!/usr/bin/env python3
"""Point dashboard cards to audited native-field comparison movies."""
from pathlib import Path
import json, shutil, subprocess

SITE=Path(__file__).resolve().parents[1]
MOV=SITE/'assets/movies'; PRE=SITE/'assets/previews'; QA=SITE/'qa/clean_movie_previews'
DATA=SITE/'data/runs.json'
d=json.loads(DATA.read_text())
notes={
 'Q1':'Native ATHDF render: Jz with reconstructed Az contours beside Vy; fixed scales.',
 'Q2':'Native ATHDF render: Jz with reconstructed Az contours beside Vy; fixed scales.',
 'Q3':'Finite valid native-field interval only; later nonfinite state is excluded.',
 'Q4':'Native ATHDF render: Jz with reconstructed Az contours beside Vy; fixed scales.',
 'Q5':'Native ATHDF render: Jz with reconstructed Az contours beside Vy; fixed scales.',
 'Q6':'Full 2×8 domain; stacked panels preserve the physical 4:1 y:x map aspect.',
 'Q7':'Captured through the latest readable native snapshot at render start; production status is tracked separately.'}
titles={'Q1':'Q1 · 5% seed baseline','Q2':'Q2 · weak white noise',
 'Q3':'Q3 · finite valid interval','Q4':'Q4 · stronger 10% seed',
 'Q5':'Q5 · thinner initial sheet','Q6':'Q6 · long outflow domain',
 'Q7':'Q7 · available native interval'}
sources={'Q1':'Q1_thin_sheet_8panel_flux.mp4','Q2':'Q2_thin_sheet_noise_8panel_flux.mp4',
 'Q3':'Q3_driven_SP_8panel.mp4','Q4':'Q4_stronger_seed_8panel_flux.mp4',
 'Q5':'Q5_thinner_sheet_8panel_flux.mp4','Q6':'Q6_large_domain_8panel_flux.mp4',
 'Q7':'Q7_low_eta_8panel_flux_partial.mp4'}
media=[]
for old in d['media']:
 run=old['run']; movie=MOV/f'{run}_Jz_Vy_clean.mp4'; poster=PRE/f'{run}_Jz_Vy_clean.png'
 if not movie.is_file(): raise FileNotFoundError(movie)
 if not poster.is_file():
  frame=QA/f'{run}_clean_t00.00.png'
  if not frame.is_file(): raise FileNotFoundError(frame)
  shutil.copy2(frame,poster)
 p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,r_frame_rate,width,height','-show_entries','format=duration','-of','json',str(movie)]))
 s=p['streams'][0];n=int(s['nb_frames']);dur=float(p['format']['duration'])
 if n<2: raise ValueError(f'{movie}: only {n} frame(s)')
 coverage=f'{n} frames · t=0–{(n-1)/10:g} code units · {s["r_frame_rate"]} display'
 media.append({'run':run,'title':titles[run],
   'src':f'assets/movies/{movie.name}','poster':f'assets/previews/{poster.name}',
   'coverage':coverage,'note':notes[run],'source':f'assets/movies/{sources[run]}',
   'width':int(s['width']),'height':int(s['height'])})
d['media']=media
DATA.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')

# Use the clean two-panel native-field poster in the run cards for Q1–Q7.
js=SITE/'assets/js/dashboard.js'; text=js.read_text()
for i in range(1,8):
 old=f'Q{i}:"Q{i}_'+('flux_preview_initial.png' if i in (1,2,4,5,6) else 'preview_initial.png' if i==3 else 'flux_preview_partial_initial.png')+'"'
 new=f'Q{i}:"Q{i}_Jz_Vy_clean.png"'
 if old not in text: raise ValueError(f'poster map entry not found: {old}')
 text=text.replace(old,new)
js.write_text(text)
print('Updated',len(media),'native-field movie cards; frames:',', '.join(f'{m["run"]}={m["coverage"].split(" · ")[0]}' for m in media))

#!/usr/bin/env python3
"""Browser-test the published dashboard's MP4 playback with real Chromium.

Run after installing Playwright/Chromium:
  PLAYWRIGHT_BROWSERS_PATH=qa/pw-browsers PYTHONPATH=qa/tools \
    python scripts/test_browser_video_playback.py

This checks every visible movie, including load, play, seek, and playback at a
nonzero time. Results and desktop/mobile screenshots are written under qa/.
"""
from __future__ import annotations
import asyncio, json, os, csv
import math
import urllib.request
from pathlib import Path
from playwright.async_api import async_playwright

ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ.get("DASHBOARD_URL","https://shivabthapa.github.io/athena-thin-sheet-tearing-study/")
OUT=ROOT/"qa"

async def main():
    OUT.mkdir(exist_ok=True)
    result={"url":BASE,"browser":"Chromium via Playwright","movies":[],"pageErrors":[],"httpErrors":[]}
    async with async_playwright() as p:
        browser=await p.chromium.launch(headless=True,args=["--no-sandbox"])
        desktop=await browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
        desktop.on("pageerror",lambda err: result["pageErrors"].append(str(err)))
        desktop.on("console",lambda msg: result["pageErrors"].append("console: "+msg.text) if msg.type=="error" else None)
        desktop.on("response",lambda r: result["httpErrors"].append({"status":r.status,"url":r.url}) if r.status>=400 else None)
        response=await desktop.goto(BASE,wait_until="networkidle",timeout=90000)
        if not response or response.status>=400: raise RuntimeError(f"Homepage HTTP failure: {response.status if response else 'no response'}")
        await desktop.wait_for_function("document.querySelectorAll('video').length > 0",timeout=30000)
        await desktop.screenshot(path=str(OUT/"redesign_desktop_top.png"),full_page=False)
        await desktop.locator("#movies").scroll_into_view_if_needed()
        await desktop.screenshot(path=str(OUT/"redesign_desktop_movies.png"),full_page=False)
        videos=desktop.locator("video")
        for i in range(await videos.count()):
            v=videos.nth(i)
            await v.scroll_into_view_if_needed()
            await v.evaluate("el => new Promise((resolve,reject) => { if(el.readyState>=1) resolve(); else {el.addEventListener('loadedmetadata',resolve,{once:true});el.addEventListener('error',()=>reject(new Error('metadata error '+(el.error?.code||''))),{once:true});el.load();} })")
            before=await v.evaluate("el=>({src:el.currentSrc,duration:el.duration,width:el.videoWidth,height:el.videoHeight,canPlay:el.canPlayType('video/mp4'),readyState:el.readyState,error:el.error?{code:el.error.code,message:el.error.message}:null})")
            print(f"Testing video {i+1}: {before['src']} duration={before['duration']}s",flush=True)
            if not isinstance(before["duration"],(int,float)) or not math.isfinite(before["duration"]) or before["duration"]<=1:
                raise RuntimeError(f"Invalid media duration/metadata: {before}")
            await v.evaluate("el=>new Promise((resolve,reject)=>{const t=Math.min(1,el.duration*0.1);if(Math.abs(el.currentTime-t)<0.01){resolve(el.currentTime);return}el.addEventListener('seeked',()=>resolve(el.currentTime),{once:true});el.currentTime=t;setTimeout(()=>reject(new Error('seek timeout')),15000)})")
            await v.evaluate("el=>el.play()")
            try:
                await v.evaluate("el=>new Promise((resolve,reject)=>{const start=el.currentTime;const done=()=>{if(el.currentTime>start+0.12){el.removeEventListener('timeupdate',done);resolve()} };el.addEventListener('timeupdate',done);setTimeout(()=>reject(new Error('playback did not advance')),12000)})")
            finally: await v.evaluate("el=>el.pause()")
            seek_to=max(0.5,min(before["duration"]*.6,before["duration"]-0.5))
            actual_seek=await v.evaluate("(el,t)=>new Promise((resolve,reject)=>{const done=()=>{el.removeEventListener('seeked',done);resolve(el.currentTime)};el.addEventListener('seeked',done,{once:true});el.currentTime=t;setTimeout(()=>reject(new Error('nonzero seek timeout')),15000)})",seek_to)
            if not isinstance(actual_seek,(int,float)) or abs(actual_seek-seek_to)>0.75:
                raise RuntimeError(f"Seek failed for {before['src']}: requested {seek_to:.2f}s, reached {actual_seek}")
            await v.evaluate("el=>new Promise((resolve,reject)=>{const start=el.currentTime;el.play().then(()=>{const done=()=>{if(el.currentTime>start+0.1){el.removeEventListener('timeupdate',done);el.pause();resolve()}};el.addEventListener('timeupdate',done);setTimeout(()=>reject(new Error('post-seek playback did not advance')),12000)}).catch(reject)})")
            final=await v.evaluate("el=>({time:el.currentTime,error:el.error?{code:el.error.code,message:el.error.message}:null,readyState:el.readyState})")
            result["movies"].append({"index":i,"initial":before,"seekTarget":seek_to,"seekReached":actual_seek,"postSeek":final,"passed":bool(before["canPlay"] and not before["error"] and not final["error"] and final["readyState"]>=2)})
        visible={Path(x["initial"]["src"]).name for x in result["movies"]}
        result["publishedAssets"]=[]
        with (ROOT/"assets/data/BROWSER_VIDEO_AUDIT.csv").open() as f:
            all_files=[r["file"] for r in csv.DictReader(f)]
        for name in all_files:
            if name in visible: continue
            handle=await desktop.evaluate_handle("name=>{const v=document.createElement('video');v.id='compat-extra';v.muted=true;v.preload='metadata';v.style.cssText='position:fixed;width:2px;height:2px;opacity:0;pointer-events:none';v.src='assets/movies/'+name;document.body.append(v);v.load();return v}",name)
            v=handle.as_element()
            try:
                metadata=await v.evaluate("el=>new Promise((resolve,reject)=>{if(el.readyState>=1){resolve({duration:el.duration,codec:el.canPlayType('video/mp4'),width:el.videoWidth,height:el.videoHeight});return}el.addEventListener('loadedmetadata',()=>resolve({duration:el.duration,codec:el.canPlayType('video/mp4'),width:el.videoWidth,height:el.videoHeight}),{once:true});el.addEventListener('error',()=>reject(new Error('MediaError '+(el.error?.code||''))),{once:true});setTimeout(()=>reject(new Error('metadata timeout')),20000)})")
                target=max(.5,min(metadata["duration"]*.5,metadata["duration"]-.5))
                reached=await v.evaluate("(el,t)=>new Promise((resolve,reject)=>{el.addEventListener('seeked',()=>resolve(el.currentTime),{once:true});el.currentTime=t;setTimeout(()=>reject(new Error('range seek timeout')),20000)})",target)
                if abs(reached-target)>.75: raise RuntimeError(f"seek reached {reached}, target {target}")
                advanced=await v.evaluate("el=>new Promise((resolve,reject)=>{const start=el.currentTime;el.addEventListener('timeupdate',()=>{if(el.currentTime>start+.1){el.pause();resolve(el.currentTime)}},{once:false});el.play().catch(reject);setTimeout(()=>reject(new Error('playback timeout')),10000)})")
                result["publishedAssets"].append({"file":name,"metadata":metadata,"seekTarget":target,"seekReached":reached,"playTime":advanced,"passed":True})
            except Exception as e:
                result["publishedAssets"].append({"file":name,"passed":False,"error":str(e)})
                raise
            finally:
                await handle.evaluate("el=>el.remove()")
        result["rangeChecks"]=[]
        if os.environ.get("SKIP_RANGE_CHECK") != "1":
            for name in all_files:
                req=urllib.request.Request(BASE+"assets/movies/"+name,headers={"Range":"bytes=0-1023","User-Agent":"thin-sheet-browser-audit"})
                with urllib.request.urlopen(req,timeout=30) as response:
                    status=response.status; ctype=response.headers.get("Content-Type",""); cr=response.headers.get("Content-Range",""); ar=response.headers.get("Accept-Ranges",""); response.read(1)
                passed=status==206 and ctype.split(";")[0]=="video/mp4" and cr.startswith("bytes 0-1023/")
                result["rangeChecks"].append({"file":name,"status":status,"contentType":ctype,"contentRange":cr,"acceptRanges":ar,"passed":passed})
        result["rangeCheckSkipped"]=os.environ.get("SKIP_RANGE_CHECK") == "1"
        mobile=await browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
        await mobile.goto(BASE,wait_until="networkidle",timeout=90000)
        await mobile.screenshot(path=str(OUT/"redesign_mobile_top.png"),full_page=False)
        await mobile.locator("#movies").scroll_into_view_if_needed()
        await mobile.screenshot(path=str(OUT/"redesign_mobile_movies.png"),full_page=False)
        result["mobile"]={"width":390,"documentWidth":await mobile.evaluate("document.documentElement.scrollWidth"),"viewportWidth":390,"overflow":await mobile.evaluate("document.documentElement.scrollWidth>innerWidth")}
        await browser.close()
    expected_visible=len(result["movies"]); expected_assets=len(all_files)
    result["expectedVisiblePlayers"]=expected_visible; result["expectedPublishedAssets"]=expected_assets
    range_ok=result["rangeCheckSkipped"] or (len(result["rangeChecks"])==expected_assets and all(x["passed"] for x in result["rangeChecks"]))
    result["passed"]=expected_visible>0 and all(m["passed"] for m in result["movies"]) and len(result["publishedAssets"])==expected_assets-len(visible) and all(m["passed"] for m in result["publishedAssets"]) and range_ok and not result["httpErrors"] and not result["pageErrors"]
    (OUT/"browser_video_playback_report.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
    if not result["passed"]: raise SystemExit(1)

if __name__=="__main__": asyncio.run(main())

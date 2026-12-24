const esc = s => String(s ?? "").replace(/[&<>\"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const link = (href, label, cls="") => `<a class="${cls}" href="${esc(href)}">${esc(label)}</a>`;

const cases = {
  Q1:{change:"5% seed baseline",result:"Sheet broadens; no confirmed tearing",state:"Complete"},
  Q2:{change:"Q1 + weak white noise",result:"Tracks Q1 at global scale",state:"Complete"},
  Q3:{change:"Driven-boundary test",result:"Invalid test",state:"Invalid"},
  Q4:{change:"10% seed",result:"One late island; sheet broadens",state:"Complete"},
  Q5:{change:"Thinner starting sheet",result:"Rapid broadening",state:"Complete"},
  Q6:{change:"4× longer outflow domain",result:"One primary-scale island; no secondary chain",state:"Complete"},
  Q7:{change:"10× lower resistivity",result:"Continuation stopped at t=47.50 after local CFL collapse",state:"Partial"},
  Q8:{change:"Lower η + 5% seed",result:"One large island; late 2.5-cell current layer unresolved",state:"Complete"},
  Q9:{change:"2× longer outflow domain",result:"Broadens; no resolved island or SP exhaust",state:"Complete"},
  Q10:{change:"Q6 + weak white noise",result:"Tracks Q6 broadening",state:"Complete"},
  Q11:{change:"Thinner starting sheet",result:"Broadens; one late primary-scale island",state:"Complete"}
};
const seeds={Q1:"5% · single mode",Q2:"5% · single mode",Q3:"1%",Q4:"10% · single mode",Q5:"5% · single mode",Q6:"10% · m=1",Q7:"10% · single mode",Q8:"5% · single mode",Q9:"10% · m=1",Q10:"10% · m=1",Q11:"10% · single mode"};
const noise={Q1:"none",Q2:"ε=10⁻⁴",Q3:"none",Q4:"none",Q5:"none",Q6:"none",Q7:"none",Q8:"none",Q9:"none",Q10:"ε=10⁻⁴",Q11:"none"};
const movieNotes = {
  Q1:["5% magnetic seed · uniform η","The sheet broadens as peak current falls."],
  Q2:["Q1 with weak continuous noise","Global evolution remains close to Q1."],
  Q3:["Driven-boundary test · invalid","Only the finite, physically valid interval is shown."],
  Q4:["10% magnetic seed","A late closed-flux island grows while the sheet broadens."],
  Q5:["Thinner initial sheet","The initially sharp sheet broadens rapidly."],
  Q6:["Four-times-longer outflow domain","One late primary-scale island; no confirmed secondary chain."],
  Q7:["Lower resistivity · stopped at t=47.50","Available output does not establish a resolved plasmoid chain."],
  Q8:["Lower η · half-strength seed","One primary-scale island; the late narrow current concentration is underresolved."],
  Q9:["Twice-longer outflow domain","The sheet broadens; no resolved secondary island chain is found."],
  Q10:["Q6 setup with weak continuous noise","Width and current histories closely track Q6."],
  Q11:["Half-thickness initial sheet","The marginally resolved sheet broadens and later develops one primary-scale island."]
};
const chosenFigures = [
  {src:"assets/figures/Q6_Q8_Q9_Q10_Q11_dynamics.png",pdf:"assets/figures/Q6_Q8_Q9_Q10_Q11_dynamics.pdf",title:"Width, current, and flow",caption:"Q8, Q9, and Q11 broaden overall; Q8 has a late unresolved current concentration."},
  {src:"assets/figures/Q6_Q8_Q9_Q10_Q11_geometry.png",pdf:"assets/figures/Q6_Q8_Q9_Q10_Q11_geometry.pdf",title:"Sheet geometry",caption:"Domain-scale length proxies are censored and do not establish local Sweet–Parker layers."},
  {src:"assets/figures/Q8_Q9_Q11_fourier_modes.png",pdf:"assets/figures/Q8_Q9_Q11_fourier_modes.pdf",title:"Outflow-direction mode histories",caption:"Seed-scale mode evolution is nonstationary; it does not establish a secondary tearing eigenmode."},
  {src:"assets/figures/Q6_Q10_width_current_flow.png",pdf:"assets/figures/Q6_Q10_width_current_flow.pdf",title:"Q6 and weak-noise Q10",caption:"Weak continuous noise makes little difference to the global evolution."}
];

fetch("data/runs.json").then(r=>{if(!r.ok) throw new Error(`HTTP ${r.status}`); return r.json();}).then(d=>{
  const body=document.querySelector("#run-table tbody");
  body.innerHTML=d.runs.map(r=>{
    const c=cases[r.id],stateClass=c.state.toLowerCase().replaceAll(" ","-");
    return `<tr><th scope="row"><span class="run-mark ${esc(r.id)}"></span>${esc(r.id)}</th><td>${esc(c.change)}</td><td>${esc(r.delta0)}</td><td>${esc(r.eta)}</td><td>${esc(seeds[r.id]||r.seed)}</td><td>${esc(noise[r.id]||"none")}</td><td>${esc(String(r.S).split(" ")[0])}</td><td><span class="result-state ${stateClass}">${esc(c.state)}</span><span class="result-copy">${esc(c.result)}</span></td></tr>`;
  }).join("");

  const featureIds=["Q6","Q8","Q9","Q10","Q11"];
  const featured=d.media.filter(m=>featureIds.includes(m.run)).sort((a,b)=>featureIds.indexOf(a.run)-featureIds.indexOf(b.run));
  const secondary=d.media.filter(m=>!featureIds.includes(m.run));
  const renderMovie=(m, featuredCard=false)=>{
    const [subtitle,takeaway]=movieNotes[m.run]||[m.run,"Simulation movie"];
    const partial=m.run==="Q7"?'<span class="movie-status">PARTIAL</span>':m.run==="Q3"?'<span class="movie-status invalid">INVALID TEST</span>':'';
    return `<article class="movie-card ${featuredCard?`movie-${m.run.toLowerCase()} featured`:"secondary"}">
      <div class="movie-head"><div><div class="movie-kicker">${esc(m.run)} ${partial}</div><h3>${esc(m.title||m.run)}</h3><p class="movie-subtitle">${esc(m.variant||subtitle)}</p></div><a class="movie-download" href="${esc(m.src)}" download aria-label="Download ${esc(m.run)} movie">Download MP4 ↓</a></div>
      <div class="video-frame" style="aspect-ratio:${Number(m.width)}/${Number(m.height)}"><video controls playsinline preload="metadata" poster="${esc(m.poster)}" aria-label="${esc(m.run)} current density and outflow movie"><source src="${esc(m.src)}" type="video/mp4">Your browser cannot play this MP4. <a href="${esc(m.src)}">Download the movie</a>.</video></div>
      <p class="movie-takeaway">${esc(takeaway)}</p>
      <p class="video-error" hidden>Playback failed in this browser. Use the MP4 download link.</p>
    </article>`;
  };
  document.querySelector("#featured-movies").innerHTML=featured.map(m=>renderMovie(m,true)).join("");
  document.querySelector("#secondary-movies").innerHTML=`<div class="secondary-head"><h3>Earlier controls</h3><span>Q1–Q5 · partial Q7</span></div><div class="secondary-grid">${secondary.map(m=>renderMovie(m,false)).join("")}</div>`;
  document.querySelectorAll("video").forEach(v=>v.addEventListener("error",()=>{const msg=v.closest(".movie-card")?.querySelector(".video-error"); if(msg) msg.hidden=false;}));

  document.querySelector("#result-grid").innerHTML=chosenFigures.map(f=>`<article class="result-card"><a class="result-image" href="${esc(f.src)}" target="_blank" rel="noopener"><img loading="lazy" src="${esc(f.src)}" alt="${esc(f.title)}"></a><div class="result-caption"><h3>${esc(f.title)}</h3><p>${esc(f.caption)}</p><a href="${esc(f.pdf)}">Vector PDF ↗</a></div></article>`).join("");
}).catch(err=>{
  document.querySelector("#run-table tbody").innerHTML=`<tr><td colspan="8">Experiment summary could not load (${esc(err.message)}).</td></tr>`;
});

const toggle=document.querySelector(".menu-toggle"),nav=document.querySelector(".topbar nav");
toggle.addEventListener("click",()=>{const opened=nav.classList.toggle("open");toggle.setAttribute("aria-expanded",String(opened));});
nav.addEventListener("click",e=>{if(e.target.closest("a")){nav.classList.remove("open");toggle.setAttribute("aria-expanded","false");}});

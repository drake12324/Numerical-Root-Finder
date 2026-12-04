'use strict';
const $=id=>document.getElementById(id);
const fmt=x=>x===null||x===undefined?'—':Number(x).toPrecision(10).replace(/(\.\d*?[1-9])0+(?=e|$)|\.0+(?=e|$)/g,'$1');
let presets={}, result=null, requestId=0, graphReady=false, plotted=null, initialView=null, resampling=false, slideIndex=0, demoIndex=null;
function equation(c){const out=[];c.forEach((v,i)=>{if(!Number.isFinite(v)||v===0)return;const p=c.length-i-1,a=Math.abs(v);let t=(p&&a===1?'':fmt(a))+(p?'x'+(['','','²','³'][p]):'');out.push((out.length?(v<0?' − ':' + '):(v<0?'−':''))+t)});return 'f(x) = '+(out.join('')||'0')}
function values(){return {method:$('method').value,degree:Number($('degree').value),coefficients:[...$('coeffs').querySelectorAll('input')].map(e=>e.value),lower:$('lower').value,upper:$('upper').value,guess:$('guess').value,tolerance:$('tolerance').value,max_iterations:$('maxIterations').value}}
function buildCoeffs(vals=[],readonly=false){$('coeffs').replaceChildren();for(let i=0;i<=Number($('degree').value);i++){let wrap=document.createElement('div'),label=document.createElement('label'),input=document.createElement('input');label.htmlFor='coef'+i;label.textContent='abcd'[i];input.id=label.htmlFor;input.type='number';input.step='any';input.value=vals[i]??'';input.readOnly=readonly;wrap.append(label,input);$('coeffs').append(wrap)}$('coeffs').style.gridTemplateColumns=`repeat(${Number($('degree').value)+1},minmax(0,1fr))`}
// Use the same column definitions for the visible table and CSV download.
const historyColumns={
  bisection:[['iter','Iteration','Iteration'],['lower','Lower (L)','Lower'],['upper','Upper (U)','Upper'],['mid','Midpoint (m)','Midpoint'],['f_mid','f(m)','f(midpoint)']],
  newton:[['iter','Iteration','Iteration'],['x','Current x','Current x'],['fx','f(x)','f(x)'],['derivative','f′(x)',"f'(x)"],['next_x','Next x','Next x']]
};
function updateHistoryHeader(method){
  const columns=historyColumns[method];
  $('historyTitle').textContent=method==='bisection'?'Bisection iterations':'Newton–Raphson iterations';
  $('historyHead').replaceChildren(...columns.map(([,label])=>{const th=document.createElement('th');th.scope='col';th.textContent=label;return th}));
}
function updateMethod(){const bis=$('method').value==='bisection';$('bounds').hidden=!bis;$('guessRow').hidden=bis;updateHistoryHeader($('method').value)}
function loadPreset(){const p=presets[$('preset').value];if(p&&$('degree').value==='3'){buildCoeffs(p.coefficients,true);$('lower').value=p.lower;$('upper').value=p.upper}else{buildCoeffs(values().coefficients,false)}}
function invalidate(message='Inputs changed. Solve to calculate.'){requestId++;result=null;$('solve').disabled=false;$('rootLabel').textContent='Approximate root';$('rootValue').textContent='—';$('rootValue').className='';$('status').className='status';$('status').textContent='Ready';$('residual').textContent='—';$('iterations').textContent='—';$('reason').textContent='Solve to see the stopping condition.';$('inputMessage').textContent=message;$('rowCount').textContent='0 rows';$('historyBody').innerHTML='<tr><td colspan="5" class="empty">Solve an equation to inspect each step.</td></tr>';$('exportCsv').disabled=true;updateMethod();drawPreview()}
function previewData(){const d=values(),c=d.coefficients.map(v=>v.trim()===''?NaN:Number(v));if(!c.every(Number.isFinite)||c[0]===0)return null;const n=k=>d[k].trim()===''?NaN:Number(d[k]);let settings={};if(d.method==='bisection'&&Number.isFinite(n('lower'))&&Number.isFinite(n('upper'))&&n('lower')<n('upper'))settings={lower:n('lower'),upper:n('upper')};else if(d.method==='newton'&&Number.isFinite(n('guess')))settings={guess:n('guess')};return {coefficients:c,settings,success:false,root:null}}
function drawPreview(){const d=previewData();$('equationPreview').textContent=d?equation(d.coefficients):'Enter valid coefficients';$('graphHint').textContent='Solve to mark the result.';drawGraph(d)}
function evalPoly(c,x){return c.reduce((a,b)=>a*x+b,0)} // graph sampling only; numerical root solver runs in Python
function sample(c,range){const x=[],y=[];for(let i=0;i<=1000;i++){const t=range[0]+(range[1]-range[0])*i/1000;x.push(t);const v=evalPoly(c,t);y.push(Number.isFinite(v)?v:null)}return {x,y}}
function viewFor(d){if(!d)return [-5,5];const s=d.settings||{};let lo,hi;if(Number.isFinite(s.lower)&&Number.isFinite(s.upper)){lo=s.lower;hi=s.upper;const pad=(hi-lo)*.2;lo-=pad;hi+=pad}else{const g=Number.isFinite(s.guess)?s.guess:0,r=d.success&&Number.isFinite(d.root)?d.root:g;lo=Math.min(g,r);hi=Math.max(g,r);const pad=Math.max(1,(hi-lo)*.3);lo-=pad;hi+=pad}return Number.isFinite(lo)&&Number.isFinite(hi)&&lo<hi?[lo,hi]:[-5,5]}
const plotConfig={responsive:true,scrollZoom:true,displaylogo:false,modeBarButtonsToRemove:['select2d','lasso2d','autoScale2d'],doubleClick:'reset'};
function drawGraph(d){if(!window.Plotly)return;const t=graphTheme();plotted=d;initialView=viewFor(d);$('graphTitle').textContent=d?equation(d.coefficients):'Polynomial graph';let traces=[],shapes=[];if(d){let c=d.coefficients,s=d.settings||{};traces.push({...sample(c,initialView),type:'scatter',mode:'lines',name:'f(x)',line:{color:t.curve,width:3},hovertemplate:'x = %{x:.7g}<br>f(x) = %{y:.7g}<extra></extra>'});for(const [key,color,name] of [['lower',t.lower,'Lower bound'],['upper',t.upper,'Upper bound'],['guess',t.lower,'Initial guess']]){if(Number.isFinite(s[key])){shapes.push({type:'line',xref:'x',yref:'paper',x0:s[key],x1:s[key],y0:0,y1:1,line:{color,width:1.5,dash:'dash'}});traces.push({x:[null],y:[null],mode:'lines',name,line:{color,dash:'dash'},hoverinfo:'skip'})}}if(d.success&&Number.isFinite(d.root)){const y=evalPoly(c,d.root);if(Number.isFinite(y))traces.push({x:[d.root],y:[y],mode:'markers',name:'Root ≈ '+fmt(d.root),marker:{color:t.root,size:11,line:{color:t.background,width:1}},hovertemplate:'x = %{x:.10g}<br>f(x) = %{y:.8g}<extra>Accepted root</extra>'})}}let layout={margin:{l:62,r:25,t:25,b:57},paper_bgcolor:t.background,plot_bgcolor:t.background,dragmode:'pan',hovermode:'closest',showlegend:true,legend:{orientation:'h',y:-.16,x:0,font:{size:11}},xaxis:{title:'x',range:initialView,showgrid:true,gridcolor:t.grid,zeroline:true,zerolinecolor:t.zero,zerolinewidth:1.2},yaxis:{title:'f(x)',showgrid:true,gridcolor:t.grid,zeroline:true,zerolinecolor:t.zero,zerolinewidth:1.2,autorange:true},shapes,font:{family:'DM Sans, Segoe UI, Arial, sans-serif',size:13,color:t.text},uirevision:String(requestId)};Plotly.react($('graph'),traces,layout,plotConfig).then(()=>{if(!graphReady){$('graph').on('plotly_relayout',onRelayout);graphReady=true}}).catch(e=>console.error('Plot:',e))}
function onRelayout(event){if(resampling||!plotted)return;const range=event['xaxis.range']||((event['xaxis.range[0]']!==undefined&&event['xaxis.range[1]']!==undefined)?[event['xaxis.range[0]'],event['xaxis.range[1]']]:null);if(!range||!range.every(Number.isFinite)||range[0]>=range[1])return;const s=sample(plotted.coefficients,range);resampling=true;Plotly.restyle($('graph'),{x:[s.x],y:[s.y]},[0]).finally(()=>{resampling=false})}
function resetGraph(){if(!plotted){drawGraph(null);return}drawGraph(plotted);Plotly.relayout($('graph'),{'xaxis.range':initialView,'yaxis.autorange':true})}
function zoom(factor){if(!graphReady)return;const layout=$('graph')._fullLayout;if(!layout)return;const range=axis=>{let [a,b]=axis.range,m=(a+b)/2,h=(b-a)*factor/2;return [m-h,m+h]};Plotly.relayout($('graph'),{'xaxis.range':range(layout.xaxis),'yaxis.range':range(layout.yaxis)})}
function renderResult(r){result=r;const valid=r.success,has=r.root!==null;$('rootLabel').textContent=!valid&&has?'Last estimate':'Approximate root';$('rootValue').textContent=fmt(r.root);$('rootValue').className=valid?'good':'bad';$('status').textContent=r.status;$('status').className='status '+(valid?'good':'bad');$('residual').textContent=fmt(r.residual);$('iterations').textContent=r.iterations;$('reason').textContent=r.reason;$('inputMessage').textContent=valid?'Calculation completed.':'No accepted root. See stopping reason.';$('rowCount').textContent=r.history.length+' rows';updateHistoryHeader(r.method);const body=$('historyBody');body.replaceChildren();if(!r.history.length){const tr=body.insertRow(),td=tr.insertCell();td.colSpan=5;td.className='empty';td.textContent=r.iterations===0?'No iterations were needed or performed.':'No history returned.'}else{const fragment=document.createDocumentFragment();for(const row of r.history){const tr=document.createElement('tr');for(const [key] of historyColumns[r.method]){const td=document.createElement('td');td.textContent=fmt(row[key]);tr.append(td)}fragment.append(tr)}body.append(fragment)}$('exportCsv').disabled=!r.history.length;$('graphHint').textContent=valid?'Green marker: accepted root.':'No accepted root marker.';drawGraph(r)}
async function solveNow(){const id=++requestId;$('solve').disabled=true;$('inputMessage').textContent='Calculating…';try{const d=values();const resp=await fetch('/api/solve',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});const r=await resp.json();if(id!==requestId)return;if(!resp.ok)throw new Error(r.error||'Calculation failed.');renderResult(r)}catch(e){if(id!==requestId)return;invalidate('Input / calculation error.');$('status').className='status bad';$('status').textContent='Invalid input';$('reason').textContent=e.message;$('inputMessage').textContent=e.message}finally{if(id===requestId)$('solve').disabled=false}}
function resetInputs(){ $('method').value='bisection';$('degree').value='3';$('preset').disabled=false;$('preset').value='x³ - 2';$('tolerance').value='0.0001';$('maxIterations').value='50';$('guess').value='1.5';loadPreset();invalidate('Inputs reset.')}
function showMode(mode){const present=mode==='presentation';$('calculator').hidden=present;$('presentation').hidden=!present;$('navCalc').classList.toggle('active',!present);$('navPres').classList.toggle('active',present);$('navCalc').setAttribute('aria-pressed',String(!present));$('navPres').setAttribute('aria-pressed',String(present));if(present)renderSlide();else requestAnimationFrame(()=>{if(graphReady)Plotly.Plots.resize($('graph'))});window.scrollTo(0,0)}
const demoCases={zero:{title:'Zero derivative · Newton–Raphson',method:'newton',degree:2,coefficients:[1,0,-4],guess:0,tolerance:.000001},approx:{title:'Noninteger root · Bisection',method:'bisection',preset:'x³ - 2',lower:1,upper:2,tolerance:.0001},invalid:{title:'Invalid bracket · Bisection',method:'bisection',preset:'x³ - 2',lower:2,upper:3,tolerance:.0001},newton:{title:'Newton–Raphson',method:'newton',degree:3,coefficients:[1,0,-1,-2],guess:1.5,tolerance:.000001},repeat:{title:'Repeated root pre-check',method:'bisection',degree:2,coefficients:[1,2,1],lower:-3,upper:0,tolerance:.0001}};
async function openDemo(key){const d=demoCases[key];if(!d)return;demoIndex=slideIndex;if(document.fullscreenElement)await document.exitFullscreen().catch(()=>{});showMode('calculator');resetInputs();$('method').value=d.method;$('degree').value=String(d.degree||3);$('preset').disabled=$('degree').value!=='3';$('preset').value=d.preset||'manual';if(d.preset)loadPreset();else buildCoeffs(d.coefficients,false);for(const k of ['lower','upper','guess','tolerance'])if(d[k]!==undefined)$(k).value=d[k];invalidate('Live example ready. Click Solve.');$('demoTitle').textContent=d.title;$('demoBanner').hidden=false;}
function full(el){if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});else if(el.requestFullscreen)el.requestFullscreen().catch(()=>{if(el.id==='graphSection')$('graphHint').textContent='Fullscreen unavailable in this browser.'});}
function exportCsv(){
  if(!result?.history.length)return;
  const columns=historyColumns[result.method];
  const text=columns.map(c=>c[2]).join(',')+'\n'+result.history.map(row=>columns.map(([key])=>row[key]??'').join(',')).join('\n');
  const url=URL.createObjectURL(new Blob([text],{type:'text/csv'})),a=document.createElement('a');
  a.href=url;a.download=result.method==='newton'?'newton_raphson_iterations.csv':'bisection_iterations.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
const sections=['Introduction','Project discussion','Application features','Conclusion, findings & recommendations'];
const slides = [
  {
    "sec": 0,
    "title": "Numerical Root Finder",
    "who": "Aaron",
    "time": "1:00",
    "notes": "Introduce Group 6 and the project, Numerical Root Finder: Bisection and Newton-Raphson Methods. All members should appear on video during their assigned discussion.",
    "image": "/static/slides/slide-01.png"
  },
  {
    "sec": 0,
    "title": "Project Background and Objectives",
    "who": "Aaron",
    "time": "1:00",
    "notes": "Explain the problem of repetitive manual calculations and the three objectives. The primary method is Bisection; Newton-Raphson is additional. Each run returns one real-root estimate.",
    "image": "/static/slides/slide-02.png"
  },
  {
    "sec": 1,
    "title": "Understanding Polynomial Roots",
    "who": "Kyra",
    "time": "1:30",
    "notes": "Define roots and the three supported polynomial degrees. Distinguish exact roots from accepted numerical estimates.",
    "image": "/static/slides/slide-03.png"
  },
  {
    "sec": 1,
    "title": "Bisection Method",
    "who": "Kyra",
    "time": "2:00",
    "notes": "Explain L, U, midpoint and interval update. Standard Bisection requires opposite signs unless an exact endpoint is found. Maximum iterations without convergence is unsuccessful. Same-sign exact-root pre-checks are additional logic.",
    "image": "/static/slides/slide-04.png"
  },
  {
    "sec": 1,
    "title": "Newton-Raphson Method",
    "who": "Reine",
    "time": "2:00",
    "notes": "Explain initial guess, derivative, tangent intercept and residual tolerance. The example uses x³ − x − 2, initial guess 1.5, tolerance 0.000001. Two updates give approximately 1.521379806.",
    "image": "/static/slides/slide-05.png"
  },
  {
    "sec": 1,
    "title": "Comparison of Numerical Methods",
    "who": "Reine",
    "time": "1:00",
    "notes": "Compare starting inputs, update rules, derivative requirements, convergence and limitations. Newton is not guaranteed to be faster or converge.",
    "image": "/static/slides/slide-06.png"
  },
  {
    "sec": 1,
    "title": "Application Architecture",
    "who": "Drake",
    "time": "1:00",
    "notes": "Explain the Python local HTTP server, frontend, numerical solvers, polynomial evaluation, presets and Plotly. Python computes roots; JavaScript displays results.",
    "image": "/static/slides/slide-07.png"
  },
  {
    "sec": 1,
    "title": "Project Development Progress",
    "who": "Drake",
    "time": "1:00",
    "notes": "Explain PR1 planning, PR2 console algorithms, PR3 desktop GUI, professor feedback and the final browser version.",
    "image": "/static/slides/slide-08.png"
  },
  {
    "sec": 1,
    "title": "System Testing and Reliability",
    "who": "Akima",
    "time": "1:30",
    "notes": "Discuss the 16 manual numerical and error-handling scenarios shown on the slide. The 19 automated backend tests are separate and overlap; do not add counts. Independent PC testing remains to be verified.",
    "image": "/static/slides/slide-09.png"
  },
  {
    "sec": 2,
    "title": "Final Application Features",
    "who": "Aaron",
    "time": "1:00",
    "notes": "Explain method selection, iteration table, CSV export and graph controls. Then move to the live demonstration.",
    "image": "/static/slides/slide-10.png"
  },
  {
    "sec": 2,
    "title": "Live Demonstration",
    "who": "Aaron",
    "time": "3:00",
    "notes": "Briefly introduce the live demo, then launch Bisection (x³ − 2, [1,2], tolerance 0.0001) and Newton-Raphson (x³ − x − 2, guess 1.5, tolerance 0.000001). Click Solve for each, demonstrate graph controls and history, then return here. If time allows, show the zero-derivative example.",
    "image": "/static/slides/slide-11.png",
    "demo": true
  },
  {
    "sec": 3,
    "title": "Findings and Limitations",
    "who": "Akima",
    "time": "1:00",
    "notes": "Explain the tested findings, one real root per run, lack of complex roots, initial guess dependence and floating-point precision.",
    "image": "/static/slides/slide-12.png"
  },
  {
    "sec": 3,
    "title": "Conclusion and Recommendations",
    "who": "Akima",
    "time": "1:00",
    "notes": "Summarize the browser application and larger interactive graph. Discuss future work: multiple roots, higher-degree polynomials and broader numerical testing. Close the recording.",
    "image": "/static/slides/slide-13.png"
  }
];
function slideHTML(s,i,interactive=true){
  const controls=interactive&&s.demo?`<div class="canva-demo-controls" aria-label="Live demonstration controls">
    <span>Live calculator examples</span>
    <button type="button" data-demo="approx">Bisection ↗</button>
    <button type="button" data-demo="newton">Newton–Raphson ↗</button>
    <button type="button" data-demo="zero">Zero derivative ↗</button>
    <button type="button" data-demo="invalid">Invalid bracket ↗</button>
  </div>`:'';
  return `<article class="slide canva-slide"><img class="canva-slide-image" src="${s.image}" alt="Slide ${i+1}: ${s.title}" width="1920" height="1080">${controls}</article>`;
}
function renderSlide(){const s=slides[slideIndex];$('slideStage').innerHTML=slideHTML(s,slideIndex);$('presentSection').textContent=sections[s.sec];$('slideCount').textContent=`${slideIndex+1} / ${slides.length} · ${s.who} · ${s.time}`;$('progress').max=slides.length;$('progress').value=slideIndex+1;$('prevSlide').disabled=slideIndex===0;$('nextSlide').disabled=slideIndex===slides.length-1;$('notesPanel').textContent=s.notes;[...$('outlineList').children].forEach((el,i)=>el.classList.toggle('active',i===slideIndex));try{sessionStorage.setItem('nrf-canva-slide',String(slideIndex))}catch{}}
function changeSlide(i){slideIndex=Math.max(0,Math.min(slides.length-1,i));renderSlide()}
$('solveForm').addEventListener('submit',e=>{e.preventDefault();solveNow()});$('clear').onclick=resetInputs;$('method').addEventListener('change',()=>{invalidate()});$('degree').addEventListener('change',()=>{$('preset').value='manual';$('preset').disabled=$('degree').value!=='3';buildCoeffs();invalidate()});$('preset').addEventListener('change',()=>{loadPreset();invalidate()});$('solveForm').addEventListener('input',e=>{if(e.target.tagName==='INPUT')invalidate()});$('zoomIn').onclick=()=>zoom(.7);$('zoomOut').onclick=()=>zoom(1/.7);$('resetGraph').onclick=resetGraph;$('fullGraph').onclick=()=>full($('graphSection'));$('fullPres').onclick=()=>full(document.querySelector('.present-main'));$('navCalc').onclick=()=>showMode('calculator');$('navPres').onclick=()=>{if(demoIndex!==null){$('returnSlide').click()}else showMode('presentation')};$('returnSlide').onclick=async()=>{if(document.fullscreenElement)await document.exitFullscreen().catch(()=>{});if(demoIndex!==null)slideIndex=demoIndex;$('demoBanner').hidden=true;demoIndex=null;showMode('presentation')};$('prevSlide').onclick=()=>changeSlide(slideIndex-1);$('nextSlide').onclick=()=>changeSlide(slideIndex+1);$('toggleNotes').onclick=()=>$('notesPanel').hidden=!$('notesPanel').hidden;$('slideStage').addEventListener('click',e=>{const b=e.target.closest('[data-demo]');if(b)openDemo(b.dataset.demo)});$('exportCsv').onclick=exportCsv;$('printDeck').onclick=()=>{document.body.classList.add('print-deck');window.print()};window.addEventListener('afterprint',()=>document.body.classList.remove('print-deck'));document.addEventListener('keydown',e=>{if($('presentation').hidden||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();changeSlide(slideIndex+1)}else if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();changeSlide(slideIndex-1)}else if(e.key==='Home'){e.preventDefault();changeSlide(0)}else if(e.key==='End'){e.preventDefault();changeSlide(slides.length-1)}});document.addEventListener('fullscreenchange',()=>{if(graphReady&&!$('calculator').hidden)setTimeout(()=>Plotly.Plots.resize($('graph')),80);$('fullGraph').textContent=document.fullscreenElement===$('graphSection')?'Exit full screen':'Full screen';$('fullPres').textContent=document.fullscreenElement===document.querySelector('.present-main')?'Exit full screen':'Full screen'});
(async()=>{try{presets=await (await fetch('/api/presets')).json();resetInputs();$('inputMessage').textContent='Ready to solve.'}catch(e){$('inputMessage').textContent='Cannot connect to the Python server. Run web_app.py and reload.';$('solve').disabled=true}try{slideIndex=Math.max(0,Math.min(slides.length-1,Number(sessionStorage.getItem('nrf-canva-slide'))||0))}catch{}slides.forEach((s,i)=>{const b=document.createElement('button');b.className='outline-item';b.textContent=`${String(i+1).padStart(2,'0')}  ${s.title}`;b.onclick=()=>changeSlide(i);$('outlineList').append(b)});$('printSlides').innerHTML=slides.map((s,i)=>slideHTML(s,i,false)).join('');renderSlide()})();

// Resize the graph workspace and iteration history without changing results.
(function setupHistoryDivider(){
  const divider=$('historyDivider'), workspace=document.querySelector('.workbench'), history=$('iterationHistory');
  const desktop=window.matchMedia('(min-width:851px)');
  let baseline=null, drag=null, resizeFrame=0;
  const clamp=(n,min,max)=>Math.min(max,Math.max(min,n));
  function resizePlot(){
    if(resizeFrame)return;
    resizeFrame=requestAnimationFrame(()=>{
      resizeFrame=0;
      if(graphReady&&!$('calculator').hidden&&window.Plotly)Plotly.Plots.resize($('graph'));
    });
  }
  function measure(){
    if(!baseline){
      const height=workspace.getBoundingClientRect().height;
      // Reserve enough space for the new result summary and a usable graph.
      const section=$('graphSection'), resultHeight=section.querySelector('.result').getBoundingClientRect().height;
      const headerHeight=section.querySelector('.graph-header').getBoundingClientRect().height;
      const footerHeight=section.querySelector('.graph-footer').getBoundingClientRect().height;
      const minHeight=Math.max(400,Math.ceil(resultHeight+headerHeight+footerHeight+190));
      baseline={height,total:height+330,min:Math.min(minHeight,height),max:height+210};
    }
    return baseline;
  }
  function apply(height){
    const b=measure(), h=clamp(Math.round(height),b.min,b.max);
    workspace.style.setProperty('--workspace-height',h+'px');
    history.style.setProperty('--history-height',Math.max(120,b.total-h)+'px');
    workspace.classList.add('split-resized');history.classList.add('split-resized');
    divider.setAttribute('aria-valuemin',String(b.min));
    divider.setAttribute('aria-valuemax',String(Math.round(b.max)));
    divider.setAttribute('aria-valuenow',String(h));
    resizePlot();
  }
  function finish(){
    if(!drag)return;
    const id=drag.id;drag=null;
    divider.classList.remove('dragging');document.body.classList.remove('resizing-history');
    if(divider.hasPointerCapture(id))divider.releasePointerCapture(id);
    resizePlot();
  }
  function reset(){
    finish();baseline=null;
    workspace.classList.remove('split-resized');history.classList.remove('split-resized');
    workspace.style.removeProperty('--workspace-height');history.style.removeProperty('--history-height');
    for(const a of ['aria-valuemin','aria-valuemax','aria-valuenow'])divider.removeAttribute(a);
    resizePlot();
  }
  divider.addEventListener('pointerdown',e=>{
    if(!desktop.matches||e.button!==0||drag)return;
    e.preventDefault();divider.focus({preventScroll:true});measure();
    drag={id:e.pointerId,y:e.clientY,height:workspace.getBoundingClientRect().height};
    divider.setPointerCapture(e.pointerId);divider.classList.add('dragging');document.body.classList.add('resizing-history');
  });
  divider.addEventListener('pointermove',e=>{
    if(drag&&e.pointerId===drag.id)apply(drag.height+e.clientY-drag.y);
  });
  divider.addEventListener('pointerup',finish);
  divider.addEventListener('pointercancel',finish);
  divider.addEventListener('lostpointercapture',finish);
  divider.addEventListener('dblclick',reset);
  divider.addEventListener('keydown',e=>{
    if(!desktop.matches)return;
    if(e.key==='ArrowUp'||e.key==='ArrowDown'){
      e.preventDefault();apply(workspace.getBoundingClientRect().height+(e.key==='ArrowUp'?-40:40));
    }else if(e.key==='Home'||e.key==='End'){
      e.preventDefault();const b=measure();apply(e.key==='Home'?b.min:b.max);
    }else if(e.key==='Enter'){e.preventDefault();reset();}
  });
  desktop.addEventListener('change',reset);
})();


// Theme changes are presentation-only and never reset inputs or results.
function graphTheme(){
  return document.documentElement.dataset.theme==='dark'
    ? {background:'#172a29',grid:'#38534e',zero:'#91afa2',text:'#c9e0d5',curve:'#78c9e0',lower:'#f0b86e',upper:'#c9afff',root:'#8be1ad'}
    : {background:'#fff',grid:'#dfe8e2',zero:'#60776e',text:'#40594e',curve:'#287f9c',lower:'#b77928',upper:'#795ca3',root:'#24854e'};
}
function refreshGraphTheme(){
  if(!graphReady||!window.Plotly)return;
  const g=$('graph'),t=graphTheme();
  const layout={paper_bgcolor:t.background,plot_bgcolor:t.background,'font.color':t.text,'xaxis.gridcolor':t.grid,'yaxis.gridcolor':t.grid,'xaxis.zerolinecolor':t.zero,'yaxis.zerolinecolor':t.zero};
  const shapes=g.layout?.shapes||[];
  // Shapes and their legend samples share the same bound colors.
  let bound=0;const settings=plotted?.settings||{};
  for(const key of ['lower','upper','guess']){
    if(Number.isFinite(settings[key])&&bound<shapes.length){layout[`shapes[${bound}].line.color`]=key==='upper'?t.upper:t.lower;bound++;}
  }
  Plotly.relayout(g,layout).catch(e=>console.error('Theme layout:',e));
  (g.data||[]).forEach((trace,i)=>{
    const name=trace.name||'';
    if(trace.mode==='markers')Plotly.restyle(g,{'marker.color':t.root,'marker.line.color':t.background},[i]).catch(()=>{});
    else if(trace.mode==='lines')Plotly.restyle(g,{'line.color':name==='f(x)'?t.curve:name==='Upper bound'?t.upper:t.lower},[i]).catch(()=>{});
  });
}
function setTheme(dark,remember=true){
  document.documentElement.dataset.theme=dark?'dark':'light';
  const button=$('themeToggle');
  button.setAttribute('aria-pressed',String(dark));
  button.setAttribute('aria-label','Dark mode');
  $('themeIcon').textContent=dark?'☀':'☾';
  button.lastElementChild.textContent=dark?'Light mode':'Dark mode';
  if(remember){try{localStorage.setItem('nrf-theme',dark?'dark':'light')}catch{}}
  refreshGraphTheme();
}
setTheme(document.documentElement.dataset.theme==='dark',false);
$('themeToggle').addEventListener('click',()=>setTheme(document.documentElement.dataset.theme!=='dark'));

<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ROV13 HUD</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700&display=swap');
  *{margin:0;padding:0;box-sizing:border-box;}
  body{background:#080c0e;color:#00e5ff;font-family:'Share Tech Mono',monospace;min-height:100vh;overflow-x:hidden;}
  :root{
    --cyan:#00e5ff;--cyan-dim:#007a8a;--cyan-dark:#003040;
    --bg:#080c0e;--bg2:#0d1519;--bg3:#111c21;
    --border:rgba(0,229,255,0.2);--border-bright:rgba(0,229,255,0.6);
    --text-dim:#4a8a94;--danger:#ff4444;--warn:#ffaa00;--green:#00ff88;
  }
  body::before{content:'';position:fixed;inset:0;background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,229,255,0.015) 2px,rgba(0,229,255,0.015) 4px);pointer-events:none;z-index:1000;}

  .topbar{display:flex;align-items:center;justify-content:space-between;padding:10px 24px;border-bottom:1px solid var(--border);background:var(--bg2);position:sticky;top:0;z-index:100;}
  .topbar-logo{font-family:'Orbitron',sans-serif;font-size:18px;font-weight:700;letter-spacing:4px;color:var(--cyan);}
  .topbar-logo span{color:var(--text-dim);font-size:11px;display:block;letter-spacing:6px;margin-top:2px;}
  .topbar-stats{display:flex;gap:24px;align-items:center;}
  .stat{text-align:center;}
  .stat-val{font-size:14px;color:var(--cyan);}
  .stat-lbl{font-size:9px;color:var(--text-dim);letter-spacing:2px;text-transform:uppercase;}
  .live-dot{width:8px;height:8px;border-radius:50%;background:var(--green);animation:pulse 1.5s infinite;}
  .live-wrap{display:flex;align-items:center;gap:8px;font-size:11px;color:var(--green);}
  @keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 0 0 rgba(0,255,136,0.4);}50%{opacity:.7;box-shadow:0 0 0 6px rgba(0,255,136,0);}}
  @keyframes pin-pulse{0%,100%{box-shadow:0 0 8px rgba(0,255,136,0.3);}50%{box-shadow:0 0 16px rgba(0,255,136,0.6);}}

  .main-grid{display:grid;grid-template-columns:1fr 340px;gap:1px;background:var(--border);min-height:calc(100vh - 57px);}
  .left-col{display:flex;flex-direction:column;gap:1px;background:var(--border);}
  .right-col{display:flex;flex-direction:column;gap:1px;background:var(--border);}
  .panel{background:var(--bg);padding:20px;}
  .panel-title{font-family:'Orbitron',sans-serif;font-size:10px;letter-spacing:3px;color:var(--text-dim);text-transform:uppercase;margin-bottom:16px;padding-bottom:8px;border-bottom:1px solid var(--border);}

  /* DPAD */
  .dpad-section{display:flex;flex-direction:column;align-items:center;gap:16px;}
  .dpad-grid{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(3,64px);gap:6px;}
  .dpad-btn{background:var(--bg3);border:1px solid var(--border);color:var(--cyan);font-size:22px;cursor:pointer;border-radius:4px;display:flex;align-items:center;justify-content:center;transition:all .1s;font-family:'Share Tech Mono',monospace;}
  .dpad-btn:hover{border-color:var(--cyan);background:var(--cyan-dark);}
  .dpad-btn.active,.dpad-btn:active{background:var(--cyan-dark);border-color:var(--cyan);box-shadow:0 0 12px rgba(0,229,255,0.3);color:#fff;}
  .key-hint{font-size:9px;color:var(--text-dim);letter-spacing:.5px;text-align:center;}

  .motor-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;}
  .motor-card{background:var(--bg3);border:1px solid var(--border);padding:14px;border-radius:4px;}
  .motor-label{font-size:10px;color:var(--text-dim);letter-spacing:2px;margin-bottom:8px;}
  .motor-bar-wrap{height:6px;background:#0a1820;border-radius:3px;overflow:hidden;margin-bottom:6px;}
  .motor-bar{height:100%;width:0%;background:var(--cyan);border-radius:3px;transition:width .15s,background .15s;}
  .motor-val{font-size:20px;color:var(--cyan);}
  .motor-dir{font-size:10px;color:var(--text-dim);margin-top:4px;letter-spacing:1px;}

  .telem-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;}
  .telem-card{background:var(--bg3);border:1px solid var(--border);padding:12px;border-radius:4px;text-align:center;}
  .telem-val{font-size:22px;color:var(--cyan);font-family:'Orbitron',sans-serif;}
  .telem-unit{font-size:10px;color:var(--text-dim);}
  .telem-lbl{font-size:9px;color:var(--text-dim);letter-spacing:2px;text-transform:uppercase;margin-top:4px;}

  /* LIDAR */
  .lidar-panel{flex:1;min-height:0;}
  .lidar-wrap{position:relative;display:flex;flex-direction:column;align-items:center;gap:10px;}
  #lidar-canvas{border:1px solid var(--border);border-radius:4px;display:block;}
  .lidar-stats{display:flex;gap:20px;font-size:10px;color:var(--text-dim);}
  .lidar-stat-val{color:var(--cyan);font-size:13px;}
  .lidar-ws-bar{display:flex;align-items:center;gap:8px;font-size:9px;letter-spacing:1px;}
  .ws-dot{width:7px;height:7px;border-radius:50%;}
  .lidar-controls{display:flex;gap:8px;margin-bottom:8px;}
  .lbtn{background:var(--bg3);border:1px solid var(--border);color:var(--text-dim);padding:4px 10px;font-size:9px;font-family:'Share Tech Mono',monospace;letter-spacing:1px;cursor:pointer;border-radius:2px;transition:all .15s;}
  .lbtn:hover{border-color:var(--cyan);color:var(--cyan);}
  .lbtn.on{border-color:var(--green);color:var(--green);}

  /* GPIO */
  .gpio-panel{overflow-y:auto;}
  .gpio-board{display:grid;grid-template-columns:1fr 24px 24px 1fr;gap:3px 4px;align-items:center;font-size:9px;max-height:340px;overflow-y:auto;padding-right:4px;}
  .gpio-board::-webkit-scrollbar{width:3px;}
  .gpio-board::-webkit-scrollbar-thumb{background:var(--cyan-dim);}
  .gpio-label{color:var(--text-dim);letter-spacing:.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:1px 4px;}
  .gpio-label.left{text-align:right;}
  .gpio-label.right{text-align:left;}
  .gpio-pin{width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:8px;font-weight:bold;cursor:pointer;border:1px solid var(--border);transition:all .2s;font-family:'Share Tech Mono',monospace;}
  .gpio-pin:hover{border-color:var(--cyan);}
  .pin-power{background:#3a0000;color:var(--danger);border-color:rgba(255,68,68,0.3);}
  .pin-gnd{background:#1a1a1a;color:#666;border-color:#333;}
  .pin-gpio{background:var(--bg3);color:var(--cyan);border-color:var(--border);}
  .pin-active{background:rgba(0,255,136,0.15)!important;color:var(--green)!important;border-color:var(--green)!important;box-shadow:0 0 8px rgba(0,255,136,0.3)!important;animation:pin-pulse 1s infinite;}
  .gpio-legend{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;font-size:9px;}
  .legend-item{display:flex;align-items:center;gap:5px;color:var(--text-dim);}
  .legend-dot{width:10px;height:10px;border-radius:50%;}

  .conn-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;}
  .conn-item{display:flex;align-items:center;gap:8px;font-size:11px;}
  .conn-dot{width:8px;height:8px;border-radius:50%;flex-shrink:0;}
  .dot-green{background:var(--green);animation:pulse 2s infinite;}
  .dot-red{background:var(--danger);}
  .dot-yellow{background:var(--warn);animation:pulse 1s infinite;}

  .tooltip{position:fixed;background:#0d2530;border:1px solid var(--border-bright);padding:8px 12px;border-radius:4px;font-size:10px;color:var(--cyan);pointer-events:none;z-index:9999;display:none;letter-spacing:.5px;max-width:180px;}
  ::-webkit-scrollbar{width:4px;}
  ::-webkit-scrollbar-track{background:var(--bg);}
  ::-webkit-scrollbar-thumb{background:var(--cyan-dim);}
</style>
</head>
<body>
<div class="tooltip" id="tooltip"></div>

<div class="topbar">
  <div class="topbar-logo">ROV13<span>10.183.0.57 &nbsp;·&nbsp; AUTONOMOUS GROUND VEHICLE</span></div>
  <div class="topbar-stats">
    <div class="stat"><div class="stat-val" id="uptime">00:00:00</div><div class="stat-lbl">Uptime</div></div>
    <div class="stat"><div class="stat-val" id="speed-top">0.0</div><div class="stat-lbl">Speed m/s</div></div>
    <div class="stat"><div class="stat-val" id="heading-top">000°</div><div class="stat-lbl">Heading</div></div>
    <div class="live-wrap"><div class="live-dot"></div>ONLINE</div>
  </div>
</div>

<div class="main-grid">

  <!-- LEFT COLUMN -->
  <div class="left-col">

    <!-- DRIVE + MOTOR -->
    <div class="panel" style="display:flex;gap:32px;align-items:flex-start;flex-wrap:wrap;">
      <div>
        <div class="panel-title">// drive controls</div>
        <div class="dpad-section">
          <div class="dpad-grid" id="dpad" style="grid-template-columns:repeat(3,64px);grid-template-rows:repeat(4,64px);display:grid;gap:6px;">
            <div></div>
            <button class="dpad-btn" data-key="w" style="grid-column:2;grid-row:1;" title="Forward">▲</button>
            <div></div>
            <button class="dpad-btn" data-key="a" style="grid-column:1;grid-row:2;" title="Left">◀</button>
            <button class="dpad-btn" data-key="stop" style="grid-column:2;grid-row:2;font-size:10px;letter-spacing:1px;background:#1a0000;border-color:rgba(255,68,68,0.4);color:var(--danger);" title="STOP (Space)">■ STOP</button>
            <button class="dpad-btn" data-key="d" style="grid-column:3;grid-row:2;" title="Right">▶</button>
            <div></div>
            <button class="dpad-btn" data-key="s" style="grid-column:2;grid-row:3;" title="Reverse">▼</button>
            <div></div>
            <button class="dpad-btn" data-key="ss" style="grid-column:1;grid-row:4;font-size:10px;" title="Reverse Mode">REV</button>
            <div style="grid-column:2;grid-row:4;display:flex;align-items:center;justify-content:center;font-size:9px;color:var(--text-dim);letter-spacing:1px;">SPACE</div>
            <div></div>
          </div>
          <div class="key-hint">W A S D / ↑ ← ↓ → &nbsp;|&nbsp; SPACE = emergency stop</div>
        </div>
      </div>
      <div style="flex:1;min-width:200px;">
        <div class="panel-title">// motor status</div>
        <div class="motor-grid">
          <div class="motor-card">
            <div class="motor-label">LEFT DRIVE</div>
            <div class="motor-bar-wrap"><div class="motor-bar" id="motor-left-bar"></div></div>
            <div class="motor-val" id="motor-left-val">0%</div>
            <div class="motor-dir" id="motor-left-dir">IDLE</div>
          </div>
          <div class="motor-card">
            <div class="motor-label">RIGHT DRIVE</div>
            <div class="motor-bar-wrap"><div class="motor-bar" id="motor-right-bar"></div></div>
            <div class="motor-val" id="motor-right-val">0%</div>
            <div class="motor-dir" id="motor-right-dir">IDLE</div>
          </div>
        </div>
      </div>
    </div>

    <!-- TELEMETRY -->
    <div class="panel">
      <div class="panel-title">// telemetry</div>
      <div class="telem-grid">
        <div class="telem-card"><div class="telem-val" id="t-speed">0.0</div><div class="telem-unit">m/s</div><div class="telem-lbl">Speed</div></div>
        <div class="telem-card"><div class="telem-val" id="t-heading">0°</div><div class="telem-unit">deg</div><div class="telem-lbl">Heading</div></div>
        <div class="telem-card"><div class="telem-val" id="t-batt">87</div><div class="telem-unit">%</div><div class="telem-lbl">Battery</div></div>
        <div class="telem-card"><div class="telem-val" id="t-temp">42</div><div class="telem-unit">°C</div><div class="telem-lbl">CPU Temp</div></div>
        <div class="telem-card"><div class="telem-val" id="t-cpu">12</div><div class="telem-unit">%</div><div class="telem-lbl">CPU Load</div></div>
        <div class="telem-card"><div class="telem-val" id="t-dist">0.0</div><div class="telem-unit">m</div><div class="telem-lbl">Distance</div></div>
      </div>
    </div>

    <!-- LIDAR -->
    <div class="panel lidar-panel">
      <div class="panel-title" style="display:flex;justify-content:space-between;align-items:center;">
        <span>// lidar — 2d scan</span>
        <div class="lidar-ws-bar">
          <div class="ws-dot" id="ws-dot" style="background:var(--warn);"></div>
          <span id="ws-label">SIMULATED</span>
        </div>
      </div>

      <div class="lidar-wrap">
        <div class="lidar-controls">
          <button class="lbtn on" id="btn-trail" onclick="toggleTrail()">TRAIL ON</button>
          <button class="lbtn" id="btn-freeze" onclick="toggleFreeze()">FREEZE</button>
          <button class="lbtn" id="btn-range" onclick="cycleRange()">RANGE: 5m</button>
          <div style="flex:1"></div>
          <span style="font-size:9px;color:var(--text-dim);align-self:center;">WS: ws://&lt;PI_IP&gt;:9090</span>
        </div>
        <canvas id="lidar-canvas"></canvas>
        <div class="lidar-stats">
          <div><div class="lidar-stat-val" id="ld-points">0</div><div>POINTS</div></div>
          <div><div class="lidar-stat-val" id="ld-maxr">0.0m</div><div>MAX RANGE</div></div>
          <div><div class="lidar-stat-val" id="ld-minr">0.0m</div><div>MIN RANGE</div></div>
          <div><div class="lidar-stat-val" id="ld-fps">0</div><div>SCAN/S</div></div>
        </div>
      </div>
    </div>

  </div>

  <!-- RIGHT COLUMN -->
  <div class="right-col">

    <!-- STATUS -->
    <div class="panel">
      <div class="panel-title">// system status</div>
      <div class="conn-grid">
        <div class="conn-item"><div class="conn-dot dot-green"></div><span>Motor Driver</span></div>
        <div class="conn-item"><div class="conn-dot dot-yellow" id="lidar-dot"></div><span>LiDAR</span></div>
        <div class="conn-item"><div class="conn-dot dot-green"></div><span>ROS2 Jazzy</span></div>
        <div class="conn-item"><div class="conn-dot dot-red"></div><span>GPS (offline)</span></div>
        <div class="conn-item"><div class="conn-dot dot-green"></div><span>Pi GPIO</span></div>
        <div class="conn-item"><div class="conn-dot dot-yellow" id="ws-status-dot"></div><span id="ws-status-lbl">rosbridge</span></div>
      </div>
    </div>

    <!-- GPIO -->
    <div class="panel gpio-panel" style="flex:1;">
      <div class="panel-title" style="display:flex;justify-content:space-between;align-items:center;">
        <span>// gpio pinout</span>
        <div style="display:flex;align-items:center;gap:8px;">
          <span id="gpio-refresh-lbl" style="color:var(--green);font-size:9px;">● POLLING</span>
          <div style="display:flex;border:1px solid var(--border);border-radius:3px;overflow:hidden;font-size:9px;">
            <button id="mode-bcm" onclick="setGpioMode('bcm')" style="padding:3px 8px;background:var(--cyan-dark);border:none;color:var(--cyan);font-family:'Share Tech Mono',monospace;letter-spacing:1px;cursor:pointer;">BCM</button>
            <button id="mode-board" onclick="setGpioMode('board')" style="padding:3px 8px;background:var(--bg3);border:none;color:var(--text-dim);font-family:'Share Tech Mono',monospace;letter-spacing:1px;cursor:pointer;">BOARD</button>
          </div>
        </div>
      </div>
      <div class="gpio-board" id="gpio-board"></div>
      <div class="gpio-legend">
        <div class="legend-item"><div class="legend-dot" style="background:#3a0000;border:1px solid rgba(255,68,68,0.4);"></div>Power</div>
        <div class="legend-item"><div class="legend-dot" style="background:#1a1a1a;border:1px solid #333;"></div>Ground</div>
        <div class="legend-item"><div class="legend-dot" style="background:var(--bg3);border:1px solid var(--border);"></div>GPIO</div>
        <div class="legend-item"><div class="legend-dot" style="background:rgba(0,255,136,0.15);border:1px solid var(--green);"></div>In Use</div>
      </div>
      <div style="margin-top:8px;font-size:9px;color:var(--text-dim);">Hover pins for details</div>
    </div>

  </div>
</div>

<script>
// ── GPIO DATA ────────────────────────────────────────────────
const PINS=[
  {n:1,label:'3V3 PWR',type:'power',bcm:null,left:'3V3'},{n:2,label:'5V PWR',type:'power',bcm:null,left:'5V'},
  {n:3,label:'GPIO 2 (SDA)',type:'gpio',bcm:2,left:'SDA1'},{n:4,label:'5V PWR',type:'power',bcm:null,left:'5V'},
  {n:5,label:'GPIO 3 (SCL)',type:'gpio',bcm:3,left:'SCL1'},{n:6,label:'Ground',type:'gnd',bcm:null,left:'GND'},
  {n:7,label:'GPIO 4',type:'gpio',bcm:4,left:'GPIO4'},{n:8,label:'GPIO 14 (TXD)',type:'gpio',bcm:14,left:'TXD0'},
  {n:9,label:'Ground',type:'gnd',bcm:null,left:'GND'},{n:10,label:'GPIO 15 (RXD)',type:'gpio',bcm:15,left:'RXD0'},
  {n:11,label:'GPIO 17',type:'gpio',bcm:17,left:'GPIO17'},{n:12,label:'GPIO 18 (PWM0)',type:'gpio',bcm:18,left:'GPIO18'},
  {n:13,label:'GPIO 27',type:'gpio',bcm:27,left:'GPIO27'},{n:14,label:'Ground',type:'gnd',bcm:null,left:'GND'},
  {n:15,label:'GPIO 22',type:'gpio',bcm:22,left:'GPIO22'},{n:16,label:'GPIO 23',type:'gpio',bcm:23,left:'GPIO23'},
  {n:17,label:'3V3 PWR',type:'power',bcm:null,left:'3V3'},{n:18,label:'GPIO 24',type:'gpio',bcm:24,left:'GPIO24'},
  {n:19,label:'GPIO 10 (MOSI)',type:'gpio',bcm:10,left:'MOSI'},{n:20,label:'Ground',type:'gnd',bcm:null,left:'GND'},
  {n:21,label:'GPIO 9 (MISO)',type:'gpio',bcm:9,left:'MISO'},{n:22,label:'GPIO 25',type:'gpio',bcm:25,left:'GPIO25'},
  {n:23,label:'GPIO 11 (SCLK)',type:'gpio',bcm:11,left:'SCLK'},{n:24,label:'GPIO 8 (CE0)',type:'gpio',bcm:8,left:'CE0'},
  {n:25,label:'Ground',type:'gnd',bcm:null,left:'GND'},{n:26,label:'GPIO 7 (CE1)',type:'gpio',bcm:7,left:'CE1'},
  {n:27,label:'ID SD',type:'gpio',bcm:0,left:'ID_SD'},{n:28,label:'ID SC',type:'gpio',bcm:1,left:'ID_SC'},
  {n:29,label:'GPIO 5',type:'gpio',bcm:5,left:'GPIO5'},{n:30,label:'Ground',type:'gnd',bcm:null,left:'GND'},
  {n:31,label:'GPIO 6',type:'gpio',bcm:6,left:'GPIO6'},{n:32,label:'GPIO 12 (PWM0)',type:'gpio',bcm:12,left:'GPIO12'},
  {n:33,label:'GPIO 13 (PWM1)',type:'gpio',bcm:13,left:'GPIO13'},{n:34,label:'Ground',type:'gnd',bcm:null,left:'GND'},
  {n:35,label:'GPIO 19',type:'gpio',bcm:19,left:'GPIO19'},{n:36,label:'GPIO 16',type:'gpio',bcm:16,left:'GPIO16'},
  {n:37,label:'GPIO 26',type:'gpio',bcm:26,left:'GPIO26'},{n:38,label:'GPIO 20',type:'gpio',bcm:20,left:'GPIO20'},
  {n:39,label:'Ground',type:'gnd',bcm:null,left:'GND'},{n:40,label:'GPIO 21',type:'gpio',bcm:21,left:'GPIO21'},
];
const ACTIVE_PINS=new Set([11,12,13,15,16,19,21,32,33]);
const PIN_ROLES={11:'Motor A IN1',12:'Motor A PWM',13:'Motor B PWM',15:'Motor A IN2',16:'Motor B IN1',19:'Motor B IN2',21:'SPI MISO',32:'PWM Motor A',33:'PWM Motor B'};

function buildGPIO(){
  const board=document.getElementById('gpio-board');board.innerHTML='';
  for(let i=0;i<PINS.length;i+=2){
    const p1=PINS[i],p2=PINS[i+1];
    const ll=document.createElement('div');ll.className='gpio-label left';ll.textContent=p1.left;
    if(ACTIVE_PINS.has(p1.n))ll.style.color='var(--green)';board.appendChild(ll);
    board.appendChild(makePin(p1));
    if(p2){board.appendChild(makePin(p2));const rl=document.createElement('div');rl.className='gpio-label right';rl.textContent=p2.left;if(ACTIVE_PINS.has(p2.n))rl.style.color='var(--green)';board.appendChild(rl);}
    else{board.appendChild(document.createElement('div'));board.appendChild(document.createElement('div'));}
  }
}
function makePin(p){
  const el=document.createElement('div');el.className='gpio-pin';
  el.classList.add(p.type==='power'?'pin-power':p.type==='gnd'?'pin-gnd':'pin-gpio');
  if(ACTIVE_PINS.has(p.n))el.classList.add('pin-active');
  el.textContent=gpioMode==='bcm'?(p.bcm!=null?p.bcm:p.n):p.n;
  el.dataset.pin=p.n;
  el.addEventListener('mouseenter',showTT);el.addEventListener('mouseleave',hideTT);
  return el;
}

let gpioMode='bcm';
function setGpioMode(mode){
  gpioMode=mode;
  document.getElementById('mode-bcm').style.background=mode==='bcm'?'var(--cyan-dark)':'var(--bg3)';
  document.getElementById('mode-bcm').style.color=mode==='bcm'?'var(--cyan)':'var(--text-dim)';
  document.getElementById('mode-board').style.background=mode==='board'?'var(--cyan-dark)':'var(--bg3)';
  document.getElementById('mode-board').style.color=mode==='board'?'var(--cyan)':'var(--text-dim)';
  buildGPIO();
}
const tt=document.getElementById('tooltip');
function showTT(e){
  const p=PINS.find(x=>x.n===parseInt(e.target.dataset.pin));if(!p)return;
  let h=`<b>Pin ${p.n}</b> — ${p.label}`;
  if(p.bcm!=null)h+=`<br>BCM GPIO ${p.bcm}`;
  if(ACTIVE_PINS.has(p.n))h+=`<br><span style="color:var(--green)">▶ ${PIN_ROLES[p.n]||'IN USE'}</span>`;
  tt.innerHTML=h;tt.style.display='block';moveTT(e);e.target.addEventListener('mousemove',moveTT);
}
function moveTT(e){tt.style.left=(e.clientX+14)+'px';tt.style.top=(e.clientY+14)+'px';}
function hideTT(e){tt.style.display='none';e.target.removeEventListener('mousemove',moveTT);}

// ── CONTROLS ─────────────────────────────────────────────────
const state={speed:0,heading:0,dist:0};let startTime=Date.now();
function setMotors(l,r,ld,rd){
  const la=Math.abs(l),ra=Math.abs(r);
  document.getElementById('motor-left-bar').style.width=la+'%';
  document.getElementById('motor-left-bar').style.background=la>0?'var(--green)':'var(--cyan)';
  document.getElementById('motor-right-bar').style.width=ra+'%';
  document.getElementById('motor-right-bar').style.background=ra>0?'var(--green)':'var(--cyan)';
  document.getElementById('motor-left-val').textContent=la+'%';
  document.getElementById('motor-right-val').textContent=ra+'%';
  document.getElementById('motor-left-dir').textContent=ld;
  document.getElementById('motor-right-dir').textContent=rd;
  state.speed=(la+ra)/200;
}
const pressed=new Set();
const keyMap={ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d',w:'w',s:'s',a:'a',d:'d'};
function stopAll(){pressed.clear();setMotors(0,0,'STOP','STOP');state.speed=0;document.querySelectorAll('.dpad-btn').forEach(b=>b.classList.remove('active'));}
function applyKeys(){
  const W=pressed.has('w'),A=pressed.has('a'),D=pressed.has('d'),R=pressed.has('rev'),S=pressed.has('s');
  if(S){setMotors(80,80,'REVERSE','REVERSE');return;}
  if(R){setMotors(80,80,'REVERSE','REVERSE');return;}
  if(W&&A)setMotors(30,80,'FWD','FWD');
  else if(W&&D)setMotors(80,30,'FWD','FWD');
  else if(W)setMotors(80,80,'FWD','FWD');
  else if(A)setMotors(0,60,'PIVOT L','PIVOT L');
  else if(D)setMotors(60,0,'PIVOT R','PIVOT R');
  else{setMotors(0,0,'IDLE','IDLE');state.speed=0;}
}
document.addEventListener('keydown',e=>{
  if(e.code==='Space'){e.preventDefault();stopAll();return;}
  const k=keyMap[e.key];if(!k)return;
  pressed.add(k);
  e.preventDefault();
  document.querySelector(`[data-key="${k}"]`)?.classList.add('active');
  applyKeys();
});
document.addEventListener('keyup',e=>{
  const k=keyMap[e.key];if(!k)return;
  pressed.delete(k);
  document.querySelector(`[data-key="${k}"]`)?.classList.remove('active');
  applyKeys();
});
document.getElementById('dpad').addEventListener('mousedown',e=>{
  const btn=e.target.closest('.dpad-btn');if(!btn)return;
  const k=btn.dataset.key;
  if(k==='stop'){stopAll();return;}
  if(k==='ss'){pressed.add('rev');}else{pressed.add(k);}
  btn.classList.add('active');applyKeys();
});
document.addEventListener('mouseup',()=>{pressed.clear();document.querySelectorAll('.dpad-btn').forEach(b=>b.classList.remove('active'));applyKeys();});

// ── TELEMETRY ────────────────────────────────────────────────
let simCPU=12,simTemp=42,simBatt=87;
setInterval(()=>{
  if(state.speed>0){
    if(pressed.has('a'))state.heading=(state.heading-3+360)%360;
    else if(pressed.has('d'))state.heading=(state.heading+3)%360;
    state.dist+=state.speed*.1;
  }
  simCPU=Math.max(5,Math.min(95,simCPU+(Math.random()-.5)*4+state.speed*20));
  simTemp=Math.max(38,Math.min(75,simTemp+(Math.random()-.45)+state.speed*2));
  simBatt=Math.max(0,simBatt-.002);
  const h=String(Math.round(state.heading)).padStart(3,'0');
  document.getElementById('t-speed').textContent=state.speed.toFixed(1);
  document.getElementById('t-heading').textContent=h+'°';
  document.getElementById('t-batt').textContent=Math.round(simBatt);
  document.getElementById('t-temp').textContent=Math.round(simTemp);
  document.getElementById('t-cpu').textContent=Math.round(simCPU);
  document.getElementById('t-dist').textContent=state.dist.toFixed(1);
  document.getElementById('speed-top').textContent=state.speed.toFixed(1);
  document.getElementById('heading-top').textContent=h+'°';
  document.getElementById('t-batt').style.color=simBatt<20?'var(--danger)':simBatt<50?'var(--warn)':'var(--cyan)';
  const s=Math.floor((Date.now()-startTime)/1000);
  document.getElementById('uptime').textContent=[Math.floor(s/3600),Math.floor((s%3600)/60),s%60].map(x=>String(x).padStart(2,'0')).join(':');
},100);

// ── GPIO POLLING ─────────────────────────────────────────────
setInterval(()=>{
  const motorOn=state.speed>0;
  document.querySelectorAll('.gpio-pin').forEach(el=>{
    const n=parseInt(el.dataset.pin);
    const active=ACTIVE_PINS.has(n)||(motorOn&&[11,12,13,15,16,32,33].includes(n));
    el.classList.toggle('pin-active',active);
  });
},500);

// ── LIDAR CANVAS ─────────────────────────────────────────────
const canvas=document.getElementById('lidar-canvas');
const ctx=canvas.getContext('2d');
let lidarRange=5,trailOn=true,frozen=false,sweepAngle=0;
let lidarPoints=[],lidarFPS=0,fpsCount=0,lastFpsTime=Date.now();
const RANGES=[5,10,20];let rangeIdx=0;
const rangeBtnLbls=['RANGE: 5m','RANGE: 10m','RANGE: 20m'];

function toggleTrail(){trailOn=!trailOn;document.getElementById('btn-trail').textContent=trailOn?'TRAIL ON':'TRAIL OFF';document.getElementById('btn-trail').classList.toggle('on',trailOn);}
function toggleFreeze(){frozen=!frozen;const b=document.getElementById('btn-freeze');b.textContent=frozen?'RESUME':'FREEZE';b.classList.toggle('on',frozen);}
function cycleRange(){rangeIdx=(rangeIdx+1)%RANGES.length;lidarRange=RANGES[rangeIdx];document.getElementById('btn-range').textContent=rangeBtnLbls[rangeIdx];lidarPoints=[];}

// Obstacle map for simulation
const obstacles=[
  {cx:1.5,cy:0.8,r:0.4},{cx:-2,cy:1.2,r:0.6},{cx:0.5,cy:-2,r:0.3},
  {cx:-1,cy:-1.5,r:0.5},{cx:3,cy:0.3,r:0.35},{cx:2.2,cy:-1.8,r:0.5},
  {cx:-3,cy:-0.5,r:0.4},{cx:0.2,cy:3,r:0.45},{cx:-2.5,cy:2,r:0.3},
];
function simScan(){
  const pts=[];const N=360;
  for(let i=0;i<N;i++){
    const ang=i*Math.PI/180;
    const dx=Math.cos(ang),dy=Math.sin(ang);
    let minT=lidarRange;
    for(const o of obstacles){
      const fx=o.cx,fy=o.cy;
      const a=1,b=2*(dx*(-fx)+dy*(-fy)),c=fx*fx+fy*fy-o.r*o.r;
      const disc=b*b-4*a*c;
      if(disc>=0){const t=(-b-Math.sqrt(disc))/(2*a);if(t>0.05&&t<minT)minT=t;}
    }
    // Add slight noise
    const r=minT<lidarRange?minT+(Math.random()-.5)*.03:lidarRange*(0.97+Math.random()*.06);
    if(r<lidarRange)pts.push({a:ang,r:Math.min(r,lidarRange)});
  }
  return pts;
}

function resizeCanvas(){
  const w=canvas.parentElement.clientWidth-40;
  const sz=Math.min(w,340);
  canvas.width=sz;canvas.height=sz;
}

function drawLidar(){
  if(!frozen)sweepAngle=(sweepAngle+0.04)%(Math.PI*2);
  const W=canvas.width,H=canvas.height,cx=W/2,cy=H/2;
  const scale=(W*.44)/lidarRange;

  // Fade trail or clear
  if(trailOn){
    ctx.fillStyle='rgba(8,12,14,0.08)';
    ctx.fillRect(0,0,W,H);
  } else {
    ctx.fillStyle='#080c0e';
    ctx.fillRect(0,0,W,H);
  }

  // Range rings
  const rings=[.25,.5,.75,1];
  rings.forEach((f,i)=>{
    const rr=f*lidarRange*scale;
    ctx.beginPath();ctx.arc(cx,cy,rr,0,Math.PI*2);
    ctx.strokeStyle=i===rings.length-1?'rgba(0,229,255,0.3)':'rgba(0,229,255,0.12)';
    ctx.lineWidth=1;ctx.stroke();
    ctx.fillStyle='rgba(0,229,255,0.4)';ctx.font='9px Share Tech Mono';
    ctx.fillText((f*lidarRange).toFixed(1)+'m',cx+rr+3,cy-3);
  });

  // Cross hairs
  ctx.strokeStyle='rgba(0,229,255,0.12)';ctx.lineWidth=.5;
  ctx.beginPath();ctx.moveTo(cx,cy-lidarRange*scale);ctx.lineTo(cx,cy+lidarRange*scale);ctx.stroke();
  ctx.beginPath();ctx.moveTo(cx-lidarRange*scale,cy);ctx.lineTo(cx+lidarRange*scale,cy);ctx.stroke();

  // Sweep sector
  const sweepSpan=0.15;
  const grad=ctx.createConicalGradient?null:null;
  ctx.save();
  ctx.beginPath();ctx.moveTo(cx,cy);
  ctx.arc(cx,cy,lidarRange*scale,sweepAngle-sweepSpan,sweepAngle);
  ctx.closePath();
  ctx.fillStyle='rgba(0,229,255,0.08)';ctx.fill();
  // Sweep line
  ctx.beginPath();ctx.moveTo(cx,cy);
  ctx.lineTo(cx+Math.cos(sweepAngle)*lidarRange*scale,cy+Math.sin(sweepAngle)*lidarRange*scale);
  ctx.strokeStyle='rgba(0,229,255,0.7)';ctx.lineWidth=1.5;ctx.stroke();
  ctx.restore();

  // Simulate scan and plot points
  if(!frozen){
    lidarPoints=simScan();
    fpsCount++;
    if(Date.now()-lastFpsTime>1000){lidarFPS=fpsCount;fpsCount=0;lastFpsTime=Date.now();}
  }

  lidarPoints.forEach(p=>{
    const px=cx+Math.cos(p.a)*p.r*scale;
    const py=cy+Math.sin(p.a)*p.r*scale;
    const near=p.r<lidarRange*.3;
    ctx.beginPath();ctx.arc(px,py,near?2.5:1.8,0,Math.PI*2);
    ctx.fillStyle=near?'rgba(255,68,68,0.85)':'rgba(0,229,255,0.75)';
    ctx.fill();
  });

  // Rover dot
  ctx.beginPath();ctx.arc(cx,cy,5,0,Math.PI*2);
  ctx.fillStyle='#00ff88';ctx.fill();
  ctx.beginPath();ctx.arc(cx,cy,9,0,Math.PI*2);
  ctx.strokeStyle='rgba(0,255,136,0.4)';ctx.lineWidth=1;ctx.stroke();

  // Stats
  if(lidarPoints.length>0){
    const maxR=Math.max(...lidarPoints.map(p=>p.r));
    const minR=Math.min(...lidarPoints.map(p=>p.r));
    document.getElementById('ld-points').textContent=lidarPoints.length;
    document.getElementById('ld-maxr').textContent=maxR.toFixed(1)+'m';
    document.getElementById('ld-minr').textContent=minR.toFixed(2)+'m';
    document.getElementById('ld-fps').textContent=lidarFPS;
  }

  requestAnimationFrame(drawLidar);
}

// ── WEBSOCKET (rosbridge_suite) ───────────────────────────────
// Uncomment and set PI_IP to connect to real LiDAR data via rosbridge
/*
const PI_IP = '10.183.0.57';
const ws = new WebSocket(`ws://${PI_IP}:9090`);
ws.onopen = () => {
  document.getElementById('ws-dot').style.background='var(--green)';
  document.getElementById('ws-label').textContent='LIVE';
  document.getElementById('ws-status-dot').className='conn-dot dot-green';
  ws.send(JSON.stringify({op:'subscribe',topic:'/scan',type:'sensor_msgs/LaserScan'}));
};
ws.onmessage = (e) => {
  const msg = JSON.parse(e.data);
  if(!msg.msg) return;
  const {ranges, angle_min, angle_increment} = msg.msg;
  lidarPoints = ranges.map((r,i) => ({
    a: angle_min + i * angle_increment,
    r: Math.min(r, lidarRange)
  })).filter(p => isFinite(p.r) && p.r > 0.05);
};
ws.onerror = ws.onclose = () => {
  document.getElementById('ws-dot').style.background='var(--danger)';
  document.getElementById('ws-label').textContent='DISCONNECTED';
};
*/

resizeCanvas();
buildGPIO();
drawLidar();
window.addEventListener('resize',()=>{resizeCanvas();});
</script>
</body>
</html>

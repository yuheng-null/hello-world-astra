"use strict";
// Arc Light: a three-lane rhythm game. One second to each gate. The lanes,
// scale and procedural scenery are the same as in the rendered sequence.
const $=id=>document.getElementById(id), clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const track=$("track"), music=$("music"), call=$("call"), button=$("start");
const glsl=`#version 300 es
precision highp float;
precision highp int;
__GLSL__
in vec2 uv;
out vec4 outColor;
void main(){
    vec2 p=(uv-.5)*vec2(res.x/res.y,1.)*clamp(1.16*res.y/res.x,1.,2.38);
    vec3 x=max(vec3(0.),scene(p)*1.16);
    vec3 c=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
    outColor=vec4(pow(clamp(c,0.,1.),vec3(.47)),1.);
}`;
const vertex=`#version 300 es
precision highp float;
out vec2 uv;
void main(){
    uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}`;
let canvas=track;
function gpu(gl){
    function compile(type,source){
        const shader=gl.createShader(type);
        gl.shaderSource(shader,source);gl.compileShader(shader);
        if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(shader));
        return shader;
    }
    const program=gl.createProgram();
    gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,compile(gl.FRAGMENT_SHADER,glsl));gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const loc={};
    for(const key of "rng live cam T s u res beat lev hit distanceM driveX bank modeMix".split(" "))
        loc[key]=gl.getUniformLocation(program,key);
    const tex=gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);
    let seed=630;
    const samples=new Uint8Array(256*256*2);
    for(let j=0;j<samples.length;j++){
        seed=(Math.imul(1664525,seed)+1013904223)>>>0;
        samples[j]=seed>>>24;
    }
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RG8,256,256,0,gl.RG,gl.UNSIGNED_BYTE,samples);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.uniform1i(loc.rng,0);gl.uniform1i(loc.live,1);
    gl.uniform1i(loc.cam,2);
    return function render(t,pos,tilt,instant){
        gl.viewport(0,0,canvas.width,canvas.height);
        const phase=Math.max(t,0);
        gl.uniform2f(loc.res,canvas.width,canvas.height);
        gl.uniform1f(loc.T,332+instant);
        gl.uniform1f(loc.s,phase);
        gl.uniform1f(loc.distanceM,phase*36);
        gl.uniform1f(loc.driveX,pos*2.12);
        gl.uniform1f(loc.bank,tilt);
        gl.uniform1f(loc.modeMix,clamp((t-14)/2));
        gl.uniform1f(loc.lev,.6);
        gl.uniform1f(loc.beat,Math.exp(-8*(phase%.5)));
        gl.drawArrays(gl.TRIANGLES,0,3);
    };
}
function lane(k){return (Math.floor(k*1.7)+(k%4)*2)%3-1}
function software(){
    // The same course remains playable even when WebGL has been disabled.
    const ctx=canvas.getContext("2d");
    return function render(t,pos,tilt,instant){
        const w=canvas.width,h=canvas.height,x=w*.5,b=h*.39;
        const v=Math.min(w*.227,h*.237),night=t>=16,blue=night?"#63ffb5":"#92ebff";
        const grad=ctx.createLinearGradient(0,0,0,h);
        grad.addColorStop(0,"#040821");grad.addColorStop(.4,night?"#166778":"#ed6572");
        grad.addColorStop(.5,"#11142c");grad.addColorStop(1,"#020216");
        ctx.fillStyle=grad;ctx.fillRect(0,0,w,h);
        ctx.fillStyle=night?"#b4ffff":"#ffc36c";ctx.beginPath();ctx.arc(x,b*.76,v*.58,0,7);ctx.fill();
        const run=Math.max(0,t);
        const bend=a=>x+v*1.12*Math.sin(instant*.8+a*2)*(1-a);
        ctx.fillStyle="#0b1128";ctx.fillRect(0,b,w,h-b);
        const line=(x1,y1,x2,y2,col,width=2)=>{
            ctx.lineWidth=width;ctx.strokeStyle=col;ctx.beginPath();
            ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke();
        };
        for(let i=-9;i<=9;i++){
            ctx.beginPath();
            for(let k=0;k<=40;k++){
                const a=k*.038;
                ctx.lineTo(bend(a)+i*a*v*.5,b+h*.38*a);
            }
            ctx.lineWidth=Math.abs(i)==3?4:1;
            ctx.strokeStyle=Math.abs(i)==3?"#ff5575":"#397b97";
            ctx.stroke();
        }
        for(let j=1;j<=32;j++){
            const a=1/((j-(run*8)%1)*.28+.45);
            line(0,b+h*.38*a,w,b+h*.38*a,"#224c72");
        }
        ctx.shadowBlur=14;ctx.shadowColor=blue;
        for(let j=Math.min(32,Math.floor(run)+7);j>Math.floor(run);j--){
            const a=1/(1+(j-run)*3.3);
            ctx.beginPath();ctx.lineWidth=5*a+1;ctx.strokeStyle=j===Math.ceil(run)?"#ffdf97":blue;
            ctx.arc(bend(a)+v*lane(j)*a,b+.275*h*a,v*.56*a,0,Math.PI*2);ctx.stroke();
        }
        ctx.save();ctx.translate(x+pos*v,b+.322*h);ctx.rotate(tilt);
        ctx.fillStyle="#e5f7ff";ctx.beginPath();
        for(const [px,py] of [[0,-1],[1,.6],[.34,.3],[0,.75],[-.34,.3],[-1,.6]])
            ctx.lineTo(px*v*.36,py*v*.36);
        ctx.closePath();ctx.fill();
        for(const sign of [-1,1])line(sign*v*.18,v*.14,sign*v*.2,v*.91,blue,6);
        ctx.restore();ctx.shadowBlur=0;
    };
}
let gl=canvas.getContext("webgl2",{alpha:false,antialias:false,depth:false,powerPreference:"high-performance"});
let renderTrack;
if(gl){
    try{renderTrack=gpu(gl)}
    catch(err){
        console.error(err);
        const backup=canvas.cloneNode();canvas.replaceWith(backup);
        canvas=backup;gl=null;
    }
}
if(!gl)renderTrack=software();
canvas.dataset.engine=gl?"WebGL2":"2D";
let quality=1, nextDraw=0;
function resize(){
    nextDraw=0;
    const w=innerWidth,h=innerHeight;
    const ratio=Math.min(window.devicePixelRatio||1,Math.sqrt(1580000/(w*h)))*quality;
    canvas.width=Math.max(1,Math.round(w*ratio));canvas.height=Math.max(1,Math.round(h*ratio));
}
window.addEventListener("resize",resize); resize();

// The music is the time source. Do not accumulate drift on slower screens.
let state="intro",clock=-2,destination=0,position=0,banking=0,scored=0,passed=0,best=0;
let fallback=false,epoch=0,feedback="",success=false,lastSignal=-10,prevTime=performance.now(),frames=0,windowAt=prevTime;
const padded=n=>String(n).padStart(2,"0");
try{best=Number(localStorage.getItem("arc-light-63"))||0}catch(e){}
function hud(){
    $("gates").textContent=padded(passed);
    $("score").textContent=padded(scored);
    const next=lane(passed+1);
    $("target").textContent="下一环　"+["左 LEFT","中 MID","右 RIGHT"][next+1];
    [...$("lanes").children].forEach((el,i)=>{
        el.classList.toggle("target",i===next+1);
        el.classList.toggle("here",i===destination+1);
    });
}
function setRunning(yes){
    $("hud").hidden=$("bottom").hidden=$("pause").hidden=!yes;
    $("panel").hidden=yes;
    call.hidden=!yes;
}
function start(){
    if(state==="run")return;
    if(state!=="paused"){
        clock=-2;destination=position=passed=scored=banking=0;
        feedback="";lastSignal=-10;
        $("progress").style.width="0%";
        music.currentTime=0;
    }
    state="run";nextDraw=0;epoch=performance.now()-1000*(clock+2);
    setRunning(true);hud();button.blur();
    if(!fallback)music.play().catch(()=>{
        if(state==="run"){fallback=true;$("sound").hidden=true;}
    });
}
function stop(resume){
    state=resume?"paused":"done";music.pause();setRunning(false);
    $("tag").textContent=resume?"暂 停　 /　 PAUSE":"弧 光　 /　 FINISH";
    $("title").textContent=resume?"ARC LIGHT":scored===32?"PERFECT":padded(scored)+" / 32";
    if(!resume&&scored>best){
        best=scored;
        try{localStorage.setItem("arc-light-63",String(best))}catch(e){}
    }
    $("notes").textContent=resume?"已穿过 "+scored+" 道光环":"穿环命中　/　最佳 BEST "+padded(best);
    button.textContent=resume?"继续竞速　/　RESUME":"再来一次　/　REPLAY";
}
function move(n){
    if(state!=="run")return;
    destination=clamp(destination+n,-1,1);hud();
}
button.addEventListener("click",start);
$("pause").addEventListener("click",()=>stop(true));
$("sound").onclick=()=>{
    music.muted=!music.muted;
    $("sound").textContent=music.muted?"音乐 OFF":"音乐 ON";
    $("sound").setAttribute("aria-pressed",String(!music.muted));
};
addEventListener("keydown",e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.repeat)return;
    const k=e.key.toLowerCase();
    if([" ","enter","arrowleft","arrowright","a","d","escape"].includes(k))e.preventDefault();
    if(k===" "||k==="enter"){
        if(k==="enter"&&e.target.closest("button")&&e.target!==button&&e.target.matches(":focus-visible"))e.target.click();
        else if(state!=="run")start();
        else stop(true);
    }
    if(k==="escape"&&state==="run")stop(true);
    if(k==="a"||k==="arrowleft")move(-1);
    if(k==="d"||k==="arrowright")move(1);
});
$("left").onclick=()=>move(-1);
$("right").onclick=()=>move(1);
addEventListener("pointerdown",e=>{
    if(state==="run"&&!e.target.closest("button"))move(e.clientX<innerWidth*.5?-1:1);
});
document.addEventListener("visibilitychange",()=>{
    if(document.hidden&&state==="run")stop(true);
});
function step(now){
    const dt=Math.min(.2,Math.max(0,(now-prevTime)*.001));
    prevTime=now;
    if(state==="run"){
        clock=fallback?(now-epoch)*.001-2:music.ended?32:music.currentTime-2;
        const error=destination-position;
        position+=error*(1-Math.exp(-17*dt));
        banking+=(clamp(-error*.81,-.54,.54)-banking)*(1-Math.exp(-13*dt));
        while(passed<32&&clock>=passed+1){
            passed++;
            success=Math.abs(position-lane(passed))<.47;
            if(success)scored++;
            feedback=success?"HIT   +1":"MISS";
            lastSignal=passed;hud();
        }
        call.className=clock>.34?"small":"";
        call.style.color=clock>.34&&!success?"#ffb4a4":"#c3fff7";
        call.textContent=clock<-.5?String(Math.ceil((-clock-.5)*2)):clock<.34?"GO":clock-lastSignal<.45?feedback:"";
        $("progress").style.width=clamp(clock/32)*100+"%";
        if(passed===32)stop(false);
    }
    const sim=state==="intro"?0:clock;
    if(now>=nextDraw){
        renderTrack(sim,position,banking,state==="intro"?now*.001:Math.max(-2,clock));
        nextDraw=state==="run"?0:state==="intro"?now+60:Infinity;
    }
    if(++frames>=30){
        if(now-windowAt>1090&&gl&&quality>.41&&!document.hidden&&state==='run'){quality*=.81;resize()}
        frames=0;windowAt=now;
    }
    requestAnimationFrame(step);
}
requestAnimationFrame(step);

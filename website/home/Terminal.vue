<template>
  <div class="screen">
    <pre class="terminal" v-pre><span class="yellow">(ssh)</span><span class="red">root</span>@aipc [ ~ ] <span class="red">#</span> fastfetch
<span class="logo" aria-hidden="true">                        <span class="red">.           </span></span><span class="purple">root</span>@<span class="purple">aipc</span>
<span class="logo" aria-hidden="true">               <span class="purple">.</span>      <span class="red">.{!           </span></span>---------
<span class="logo" aria-hidden="true">             <span class="purple">.L!</span>     <span class="red">J@||*          </span></span><span class="red">OS</span>: Afterglow (13.3.1) armv5tejl
<span class="logo" aria-hidden="true">           <span class="purple">gJJJJL`</span> <span class="red">g@FFS"           </span></span><span class="red">Host</span>: Anyka AK7802 Netbook
<span class="logo" aria-hidden="true">        <span class="purple">,@FFFJF`</span><span class="red">_g@@LLP`            </span></span><span class="red">Kernel</span>: Linux 7.3.11-aipc-2026-12-25
<span class="logo" aria-hidden="true">      <span class="purple">_@FFFFF`</span><span class="red">_@@@@@P`</span>        <span class="blue">.     </span></span><span class="red">Uptime</span>: 39 mins
<span class="logo" aria-hidden="true">    <span class="purple">J@@@LLF</span> <span class="red">_@@@@@P`</span>        <span class="blue">.J!     </span></span><span class="red">Packages</span>: 229 (dpkg)
<span class="logo" aria-hidden="true">  <span class="purple">g@@@@@"</span> <span class="red">_@@@@@P`</span><span class="yellow">.</span>       <span class="blue">.L|||*    </span></span><span class="red">Shell</span>: bash 5.2.37
<span class="logo" aria-hidden="true"><span class="purple">g@@@@M"</span>     <span class="red">"VP`</span><span class="yellow">.L!</span>     <span class="blue">&lt;@JJJJ`     </span></span><span class="red">Cursor</span>: Adwaita
<span class="logo" aria-hidden="true"> <span class="purple">"@N"</span>         <span class="yellow">:||||!</span>  <span class="blue">JFFFFS"       </span></span><span class="red">Terminal</span>: /dev/pts/0 10.5p1
<span class="logo" aria-hidden="true">           <span class="yellow">.{JJ||F`</span><span class="blue">_gFFFF@'         </span></span><span class="red">CPU</span>: ak7802
<span class="logo" aria-hidden="true">         <span class="yellow">.@FJJJF`</span><span class="blue">,@LFFFF`           </span></span><span class="red">Memory</span>: 22.15 MiB / 54.27 MiB (<span class="green">41%</span>)
<span class="logo" aria-hidden="true">       <span class="yellow">_@FFFFF</span>   <span class="blue">VLLLP`             </span></span><span class="red">Swap</span>: 3.48 MiB / 256.00 MiB (<span class="green">1%</span>)
<span class="logo" aria-hidden="true">     <span class="yellow">J@@LL@"</span>      <span class="blue">`"                </span></span><span class="red">Disk (/)</span>: 1.96 GiB / 57.49 GiB (<span class="green">3%</span>) - ext4
<span class="logo" aria-hidden="true">      <span class="yellow">V@@"                          </span></span><span class="red">Locale</span>: C.UTF-8

<span class="palette" aria-hidden="true"><i style="background: #111114"></i><i style="background: #ff375f"></i><i style="background: #29c85e"></i><i style="background: #eaac29"></i><i style="background: #354afe"></i><i style="background: #c855ec"></i><i style="background: #27c7e7"></i><i style="background: #c9c9d5"></i></span>
<span class="palette" aria-hidden="true"><i style="background: #888899"></i><i style="background: #ff8299"></i><i style="background: #77ff77"></i><i style="background: #ffff87"></i><i style="background: #8487ff"></i><i style="background: #ff97ff"></i><i style="background: #84ffff"></i><i style="background: #ffffff"></i></span>

<span class="yellow">(ssh)</span><span class="red">root</span>@aipc [ ~ ] <span class="red">#</span> ▂</pre>
  </div>
</template>

<style scoped>
.screen {
  container-type: inline-size;
  min-width: 0;
}

/* The font size follows the width of the box, so that the output fits.
   A minimum font size set in the browser can enlarge the text; the box then scrolls. */
.terminal {
  --red: #da1e28;
  --green: #198038;
  --yellow: #8e6a00;
  --blue: #0f62fe;
  --purple: #8a3ffc;
  margin: 0;
  padding: 2.05em 2.1em;
  background: var(--cds-layer-01);
  color: var(--cds-text-primary);
  font: 400 1.92cqw / 1.23 "IBM Plex Mono", Menlo, Consolas, monospace;
  text-rendering: geometricPrecision;
  overflow-x: auto;
}

.dark .terminal {
  --red: #ff7a91;
  --green: #29c85e;
  --yellow: #ffe47c;
  --blue: #638bff;
  --purple: #d486ff;
  background: #111114;
  color: #f7f7fd;
}

.logo {
  font-weight: 600;
}

.red {
  color: var(--red);
}

.green {
  color: var(--green);
}

.yellow {
  color: var(--yellow);
}

.blue {
  color: var(--blue);
}

.purple {
  color: var(--purple);
}

.palette {
  margin-left: 36ch;
}

.palette i {
  display: inline-block;
  width: 3ch;
  height: 1lh;
  vertical-align: top;
}

@media (max-width: 959px) {
  .screen {
    max-width: 600px;
    width: 100%;
    justify-self: center;
  }
}
</style>

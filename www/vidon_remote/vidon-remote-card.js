const QUICK = ['room_off','light','power_toggle','ktv','music','movie'];
const ROWS = [
  ['movie','music','ktv','power_toggle'], ['custom1','custom2','custom3','light'],
  ['home',null,null,'setup'],
  ['menu',null,null,'back'],
  ['number_1','number_2','number_3','number_4'], ['number_5','number_6','number_7','number_8'],
  ['number_9','number_0','dot','del'],
];
const DOT_KEYS = {custom1:1,custom2:2,custom3:3};
const KEY_ALIASES = {ch_prev:'skip_rev',ch_next:'skip_fwd'};
const NAV = [null,'up',null,'left','ok','right',null,'down',null];
const EXTRA = [
  ['画面与声音',['resolution','ratio','subtitle','audio']],
  ['彩色键',['red','green','yellow','blue']],
  ['播放控制',['play','pause','stop','skip_rev','skip_fwd']],
  ['电源与静音',['power_on','stand_by','reboot','mute_on','mute_off','room_off']],
  ['方向长按与松开',['start_up','stop_up','start_down','stop_down','start_left','stop_left','start_right','stop_right']],
];
const LABELS = {
  room_off:'离家',light:'灯光',power_toggle:'电源',ktv:'KTV',music:'音乐',movie:'电影',
  custom1:'一点',custom2:'两点',custom3:'三点',home:'主页',setup:'设置',menu:'菜单',back:'返回',
  up:'上',down:'下',left:'左',right:'右',ok:'OK',volume_up:'音量＋',volume_down:'音量－',info:'信息',mute_toggle:'静音',
  resolution:'分辨率',ratio:'宽高比',subtitle:'字幕',audio:'音轨',red:'红·音轨',green:'绿·字幕',yellow:'黄·保留',blue:'蓝·字幕位',
  dot:'.',del:'删除',play:'播放',pause:'暂停',stop:'停止',skip_rev:'上一曲',skip_fwd:'下一曲',
  ch_prev:'上一章（CH－）',ch_next:'下一章（CH＋）',
  power_on:'开机',stand_by:'待机',reboot:'重启',mute_on:'静音开',mute_off:'静音关',
  start_up:'上·按下',stop_up:'上·松开',start_down:'下·按下',stop_down:'下·松开',start_left:'左·按下',stop_left:'左·松开',start_right:'右·按下',stop_right:'右·松开',
};
const ICONS = {room_off:'vidon-exit',light:'lightbulb-outline',power_toggle:'power',ktv:'vidon-mic',music:'music-note',movie:'movie-open-outline',up:'chevron-up',down:'chevron-down',left:'chevron-left',right:'chevron-right'};
const REMOTE_ICONS = {...ICONS,home:'home-outline',setup:'vidon-settings',menu:'menu',back:'undo',volume_up:'plus',volume_down:'minus',info:'information-outline',mute_toggle:'volume-off',del:'backspace-outline',play:'play',pause:'pause',stop:'stop',skip_rev:'skip-previous',skip_fwd:'skip-next',ch_prev:'minus',ch_next:'plus'};
const KEY_COLORS = {red:'#e8717f',green:'#62bd86',yellow:'#eac153',blue:'#68a4ed'};
const STYLES = `
  :host{display:block;color:var(--primary-text-color);font-family:var(--primary-font-family,system-ui,sans-serif)}
  ha-card{display:block;padding:8px 10px 10px;box-sizing:border-box}
  button,input,select{font:inherit;color:inherit;box-sizing:border-box}
  button,summary,select{cursor:pointer}
  button:focus-visible,summary:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--primary-color,#2677a9);outline-offset:2px}
  button:disabled{cursor:default;opacity:.55}
  .open{width:100%;min-height:44px;border:0;border-radius:10px;background:transparent;text-align:start;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:4px;color:inherit;margin-bottom:6px}
  .open:hover{background:var(--secondary-background-color,var(--card-background-color))}
  .open-label{min-width:0;display:flex;align-items:center;gap:8px;font-weight:650;overflow-wrap:anywhere}
  .open-mark,.open-affordance{display:flex;flex:none;align-items:center;justify-content:center;color:var(--secondary-text-color)}
  .open-mark{width:34px;height:34px;border-radius:10px;background:var(--secondary-background-color,var(--card-background-color));color:var(--primary-color)}
  .open-affordance{gap:2px;font-size:.72rem;font-weight:600}
  .grid{display:grid;gap:6px;grid-template-columns:repeat(var(--cols,4),minmax(0,1fr));margin-bottom:6px}
  .quick{margin:0}
  .key,.close,.aux{border:1px solid var(--divider-color);border-radius:10px;background:var(--secondary-background-color,var(--card-background-color));color:inherit;min-height:44px;padding:4px;overflow-wrap:anywhere}
  .key{display:flex;align-items:center;justify-content:center;gap:4px;text-align:center;font-size:.82rem;line-height:1.15}
  .key ha-icon,.open ha-icon{--mdc-icon-size:18px;flex:none}
  .key svg{flex:none}
  .quick .key :is(ha-icon,svg){color:var(--secondary-text-color)}
  .key:hover:not(:disabled),.close:hover,.aux:hover:not(:disabled){border-color:var(--primary-color)}
  .key:active:not(:disabled),.aux:active:not(:disabled){transform:scale(.97)}
  .status{margin:8px 0 0;font-size:.83rem;color:var(--secondary-text-color)}.status:empty{display:none}
  .remote-shell{container-type:inline-size;max-width:340px;margin:0 auto 8px;padding:12px 8px 14px;border:1px solid #3e444d;border-radius:26px;background:linear-gradient(145deg,#2b2e33,#191b20 68%);box-shadow:0 6px 12px rgb(0 0 0 / 22%);color:#eef2f6}
  .remote-shell .grid{gap:6px}.remote-shell .key{border-color:#4d535d;background:#30343b;color:#eef2f6;border-radius:10px;min-height:44px;font-size:.76rem;font-weight:550}
  .remote-shell .key:hover:not(:disabled){background:#3b424b;border-color:#a9bfd7}.remote-shell .key:focus-visible{outline-color:#a6dcff}
  .top-grid{margin-bottom:6px}.remote-shell .top-grid .key[data-key=power_toggle]{background:#5d3338;border-color:#bc717b}
  .nav-cluster{display:grid;grid-template-columns:minmax(44px,1fr) 162px minmax(44px,1fr);gap:4px;align-items:center;margin:12px 0}
  .nav-side{display:grid;gap:8px}.remote-shell .nav-side .key{padding-inline:1px;border-radius:12px}
  .remote-shell .dpad{box-sizing:border-box;width:162px;aspect-ratio:1;margin:0;grid-template-columns:repeat(3,48px);grid-template-rows:repeat(3,48px);place-content:center;gap:3px;border:1px solid #59616a;border-radius:50%;background:radial-gradient(circle at 50% 25%,#333840,#20242a 66%);box-shadow:inset 0 0 0 3px #16191d,0 3px 6px rgb(0 0 0 / 36%)}
  .remote-shell .dpad .key{min-height:48px;padding:0;border-radius:50%;background:transparent;border-color:transparent;font-size:0}.remote-shell .dpad .key ha-icon{--mdc-icon-size:25px}
  .remote-shell .dpad .key:hover:not(:disabled){background:#3b414a;border-color:#697a8b}
  .remote-shell .dpad .key[data-key=ok]{background:#4b545f;color:#fff;border-color:#82909f;font-size:.87rem;font-weight:750}
  .remote-shell .dpad .key[data-key=ok]:hover:not(:disabled){background:#5b6775}
  .remote-shell .dpad .key:focus-visible{outline-offset:-3px}
  .dots{display:flex;align-items:center;justify-content:center;gap:4px;height:20px}.dots .dot{width:9px;height:9px;border-radius:50%;background:currentColor;flex:none}
  .control-row{display:grid;grid-template-columns:60px minmax(0,1fr) 60px;gap:10px;align-items:center;justify-items:center;margin:14px 0 8px}
  .control-center{display:flex;flex-direction:column;gap:10px;align-items:center}
  .remote-shell .control-center .key{width:46px;height:46px;border-radius:50%;padding:0}
  .rocker{width:60px;display:grid;grid-template-rows:1fr auto 1fr;border:1px solid #4d535d;border-radius:26px;background:#30343b;overflow:hidden;text-align:center}
  .remote-shell .rocker .key{border:0;border-radius:0;background:transparent;min-height:46px}
  .remote-shell .rocker .key:first-child{border-radius:26px 26px 0 0}.remote-shell .rocker .key:last-child{border-radius:0 0 26px 26px}
  .remote-shell .rocker .key:focus-visible{outline-offset:-4px}
  .rocker-mark{display:grid;place-items:center;min-height:22px;color:#c0cad5;font-size:.72rem;font-weight:700;letter-spacing:.06em;pointer-events:none}
  .rocker-mark ha-icon{--mdc-icon-size:15px}
  .key-group + .key-group{margin-top:8px}
  .color-grid .key{border-block-end-width:3px}
  @container (width < 258px){.nav-cluster{grid-template-columns:repeat(2,minmax(44px,1fr));gap:8px}.remote-shell .dpad{grid-column:1/-1;grid-row:1;justify-self:center}.nav-side{grid-row:2;grid-template-columns:repeat(2,minmax(44px,1fr));gap:6px}.control-row{grid-template-columns:52px minmax(0,1fr) 52px;gap:6px}.rocker{width:52px}.remote-shell .control-center .key{width:42px;height:42px}}
  @media(max-width:360px){.quick .key{font-size:.75rem;gap:3px}.open-affordance{gap:0}}
  dialog{box-sizing:border-box;width:min(var(--vidon-dialog-width, 440px), calc(100vw - 24px));max-width:none;max-height:min(var(--vidon-dialog-height, 720px),calc(100dvh - 24px));padding:0;border:1px solid var(--divider-color);border-radius:var(--ha-card-border-radius,16px);background:var(--card-background-color,var(--primary-background-color));color:inherit;overflow:hidden}
  dialog::backdrop{background:var(--dialog-backdrop-color,color-mix(in srgb,var(--primary-text-color) 40%,transparent))}
  .panel{display:flex;flex-direction:column;max-height:inherit}
  .bar{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 14px}
  .bar h2{margin:0;font-size:1.1rem;overflow-wrap:anywhere}.close{min-width:44px;background:transparent;font-size:1.4rem}
  .scroll{padding:12px 14px;overflow:auto;overscroll-behavior:contain;min-height:0}
  details{margin-top:12px}summary{min-height:44px;align-content:center;font-weight:600}
  .aux{min-width:44px}
  h3{font-size:.86rem;margin:10px 0 6px;color:var(--secondary-text-color)}
  .state-row{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:44px;font-size:.85rem;padding:4px 0}
  .state-row output{text-align:right;overflow-wrap:anywhere}.state-row select,.state-row input{min-width:0;max-width:60%;min-height:44px;border:1px solid var(--divider-color);border-radius:8px;background:var(--secondary-background-color,var(--card-background-color));padding:4px}
  .status.modal{flex:none;padding:0 14px 10px}
  @media(prefers-reduced-motion:reduce){.key:active,.aux:active{transform:none}}
`;

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
}
const SVG_NS='http://www.w3.org/2000/svg';
const MIC_PATH='M8 7.5h8M9.6 10.3l1.15 10.1a1.26 1.26 0 0 0 2.5 0l1.15-10.1';
const SETTINGS_PATH='M10.2 3h3.6l.5 2.7 1.5.9 2.6-.9 1.8 3.1-2.1 1.8v1.8l2.1 1.8-1.8 3.1-2.6-.9-1.5.9-.5 2.7h-3.6l-.5-2.7-1.5-.9-2.6.9-1.8-3.1 2.1-1.8v-1.8L3.8 8.8l1.8-3.1 2.6.9 1.5-.9z';
const EXIT_PATH='M13 8V4H4v16h9v-4M9 12h12m-3-3 3 3-3 3';
function svgEl(tag,attrs) {
  const node=document.createElementNS(SVG_NS,tag);
  for(const [name,value] of Object.entries(attrs)) node.setAttribute(name,value);
  return node;
}
function icon(name) {
  if(name==='vidon-mic'||name==='vidon-settings'||name==='vidon-exit') {
    const svg=svgEl('svg',{viewBox:'0 0 24 24',width:'18',height:'18',fill:'none',stroke:'currentColor','stroke-width':'2','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true',focusable:'false'});
    if(name==='vidon-mic') {
      const group=svgEl('g',{transform:'rotate(38 12 12)'});
      group.append(svgEl('circle',{cx:'12',cy:'6.5',r:'4.5'}),svgEl('path',{d:MIC_PATH}));
      svg.append(group);
    } else if(name==='vidon-settings') {
      svg.append(svgEl('path',{d:SETTINGS_PATH}),svgEl('circle',{cx:'12',cy:'12',r:'2.7'}));
    } else {
      svg.append(svgEl('path',{d:EXIT_PATH}));
    }
    return svg;
  }
  const node=el('ha-icon'); node.setAttribute('icon',`mdi:${name}`); node.setAttribute('aria-hidden','true'); return node;
}
function dotsIcon(count) {
  const wrap=el('span','dots'); wrap.setAttribute('aria-hidden','true');
  for (let i=0;i<count;i++) wrap.append(el('i','dot'));
  return wrap;
}

class VidonRemoteCard extends HTMLElement {
  constructor() { super(); this.attachShadow({mode:'open'}); this.busy=new Set(); this.controls=[]; }
  setConfig(config) {
    if (!config || typeof (config.entity_prefix ?? 'vidon_player') !== 'string' || !/^[a-z0-9_]+$/.test(config.entity_prefix ?? 'vidon_player')) {
      throw new Error('entity_prefix 必须为小写字母、数字或下划线');
    }
    if (config.entity_map != null && (typeof config.entity_map !== 'object' || Array.isArray(config.entity_map) || Object.values(config.entity_map).some(v=>typeof v!=='string'||!/^\w+\.\w+$/.test(v)))) {
      throw new Error('entity_map 必须为完整实体 ID 映射');
    }
    this.config={...config}; this.entityPrefix=config.entity_prefix ?? 'vidon_player';
    this.render();
  }
  set hass(value) { this.ha=value; this.sync(); }
  getCardSize() { return 3; }
  getGridOptions() { return {columns:6,min_columns:6,rows:3}; }
  static getStubConfig() { return {entity_prefix:'vidon_player'}; }
  entityId(domain,key) { const id=`${domain}.${this.entityPrefix}${key?'_'+key:''}`; return this.config.entity_map?.[id] ?? id; }
  state(id) { return this.ha?.states?.[id]; }
  available(id) { const s=this.state(id); return !!s && s.state!=='unavailable'; }
  lookupLabel(key) { return LABELS[key] ?? key.replace(/^number_/,''); }
  announce(text) {
    const active=this.dialog?.open ? this.detailStatus : this.cardStatus;
    if (active) active.textContent=text;
  }
  async execute(domain,service,id,data={},label='操作') {
    if (this.busy.has(id) || !this.available(id)) return;
    this.busy.add(id); this.sync();
    const dialog=this.dialog;
    try { await this.ha.callService(domain,service,data,{entity_id:id}); if(this.dialog===dialog) this.announce(`${label}：请求已发送`); }
    catch { if(this.dialog===dialog) this.announce(`${label}未执行，请检查设备或权限。`); }
    finally { this.busy.delete(id); this.sync(); }
  }
  action(domain,service,id,label,data={},cls='aux') {
    const b=el('button',cls,label); b.type='button';
    b.addEventListener('click',e=>{e.stopPropagation(); this.execute(domain,service,id,data,label);});
    this.controls.push(()=>{b.disabled=!this.available(id)||this.busy.has(id);});
    return b;
  }
  key(key, showIcon=false) {
    if (!key) {const gap=el('span'); gap.setAttribute('aria-hidden','true'); return gap;}
    const label=this.lookupLabel(key);
    const entityKey=KEY_ALIASES[key] ?? key;
    const b=this.action('button','press',this.entityId('button',entityKey),label,{},'key'); b.dataset.key=entityKey;
    if (DOT_KEYS[key]) { b.replaceChildren(dotsIcon(DOT_KEYS[key])); b.setAttribute('aria-label',label); return b; }
    const iconName=REMOTE_ICONS[key];
    if (showIcon && iconName) { b.replaceChildren(icon(iconName)); b.setAttribute('aria-label',label); }
    if (KEY_COLORS[key]) b.style.borderBlockEndColor=KEY_COLORS[key];
    return b;
  }
  grid(keys,cols=4,cls='') {
    const grid=el('div',`grid ${cls}`); grid.style.setProperty('--cols',cols);
    keys.forEach(key=>grid.append(this.key(key,true))); return grid;
  }
  handset() {
    const shell=el('div','remote-shell');
    const side=(column)=>{
      const stack=el('div','nav-side');
      stack.append(this.key(ROWS[2][column],true),this.key(ROWS[3][column],true));
      return stack;
    };
    const nav=el('div','nav-cluster');
    nav.append(side(0),this.grid(NAV,3,'dpad'),side(3));
    const rocker=(topKey,mark,bottomKey,label)=>{
      const r=el('div','rocker'); r.setAttribute('role','group'); r.setAttribute('aria-label',label);
      r.append(this.key(topKey,true),mark,this.key(bottomKey,true));
      return r;
    };
    const chMark=el('span','rocker-mark','CH'); chMark.setAttribute('aria-hidden','true');
    const volMark=el('span','rocker-mark','VOL'); volMark.setAttribute('aria-hidden','true');
    const center=el('div','control-center');
    center.append(this.key('info',true),this.key('mute_toggle',true));
    const control=el('div','control-row');
    control.append(
      rocker('ch_next',chMark,'ch_prev','章节切换'),
      center,
      rocker('volume_up',volMark,'volume_down','音量')
    );
    shell.append(
      this.grid(ROWS[0],4,'top-grid'),
      this.grid(ROWS[1],4,'top-grid'),
      nav,
      control,
      ...ROWS.slice(4).map(row=>this.grid(row))
    );
    return shell;
  }
  selector(key,label) {
    const id=this.entityId('select',key), row=el('label','state-row',label), select=el('select');
    row.append(select); let prevOptions='';
    select.addEventListener('change',()=>this.execute('select','select_option',id,{option:select.value},label));
    this.controls.push(()=>{
      const s=this.state(id); const opts=s?.attributes?.options ?? []; const signature=JSON.stringify(opts);
      if (signature!==prevOptions) {select.replaceChildren(...opts.map(o=>{const n=el('option','',o); n.value=o; return n;})); prevOptions=signature;}
      select.disabled=!opts.length||!this.available(id)||this.busy.has(id);
      if (select.value!==s?.state) select.value=s?.state ?? '';
    }); return row;
  }
  stateRow(domain,key,label) {
    const row=el('div','state-row',label), out=el('output'); row.append(out);
    const id=this.entityId(domain,key);
    this.controls.push(()=>{const s=this.state(id); const text=s?(this.ha.formatEntityState?.(s)||s.state):'未找到实体'; if(out.textContent!==text) out.textContent=text;});
    return row;
  }
  extras() {
    const details=el('details'); this.more=details; details.append(el('summary','','更多实体'));
    details.append(el('h3','','播放器设置'),this.selector('target','播放器目标'),this.selector('ratio','画面比例'),this.selector('display','显示模式'));
    EXTRA.forEach(([label,keys])=>details.append(el('h3','',label),this.grid(keys,4,keys[0]==='red'?'color-grid':'')));
    details.append(el('h3','','设备状态'),this.stateRow('media_player','','媒体播放器'),this.stateRow('remote','','遥控实体'),this.stateRow('sensor','media_title','当前媒体'),this.stateRow('sensor','last_key','最近按键'));
    const row=el('form','state-row'), input=el('input'), submit=el('button','aux','发送'), id=this.entityId('notify','');
    input.type='text'; input.required=true; input.placeholder='输入消息'; input.setAttribute('aria-label','播放器通知内容'); row.append(input,submit);
    row.addEventListener('submit',e=>{e.preventDefault(); const message=input.value.trim(); if(message) this.execute('notify','send_message',id,{message},'通知');});
    this.controls.push(()=>{submit.disabled=!this.available(id)||this.busy.has(id);}); details.append(row);
    return details;
  }
  status(cls='') {const node=el('p',`status ${cls}`);node.setAttribute('role','status');return node;}
  render() {
    this.dialog?.close(); this.controls=[];
    const title=this.config.name || '威动播放器';
    const style=el('style','',STYLES), card=el('ha-card'), open=el('button','open');
    const titleNode=el('span','open-label'), mark=el('span','open-mark'), affordance=el('span','open-affordance','完整遥控器');
    mark.append(icon('remote-tv')); titleNode.append(mark,el('span','',title));
    affordance.append(icon('chevron-right')); open.append(titleNode,affordance); open.type='button';
    open.setAttribute('aria-label',`打开${title}完整遥控器`); open.setAttribute('aria-haspopup','dialog');
    this.cardStatus=this.status(); card.append(open,this.grid(QUICK,3,'quick'),this.cardStatus);
    const dialog=el('dialog'), panel=el('div','panel'), bar=el('header','bar'), heading=el('h2','',`${title}遥控器`);
    heading.id='vidon-dialog-title'; dialog.setAttribute('aria-labelledby',heading.id);
    const close=el('button','close','×'); close.type='button'; close.setAttribute('aria-label','关闭遥控器'); close.autofocus=true;
    close.addEventListener('click',()=>dialog.close()); bar.append(heading,close);
    const scroll=el('div','scroll');
    scroll.append(this.handset(),this.extras());
    this.detailStatus=this.status('modal'); panel.append(bar,scroll,this.detailStatus); dialog.append(panel);
    this.dialog=dialog;
    open.addEventListener('click',()=>{
      if(dialog.open)return;
      this.more.open=false; this.detailStatus.textContent=''; dialog.showModal(); scroll.scrollTop=0; close.focus();
    });
    dialog.addEventListener('close',()=>{if(open.isConnected)open.focus();});
    let backdrop=false;
    dialog.addEventListener('pointerdown',e=>{backdrop=e.target===dialog;});
    dialog.addEventListener('click',e=>{if(backdrop&&e.target===dialog)dialog.close();backdrop=false;});
    this.shadowRoot.replaceChildren(style,card,dialog); this.sync();
  }
  sync() { this.controls.forEach(update=>update()); }
}
if (!customElements.get('vidon-remote-card')) customElements.define('vidon-remote-card',VidonRemoteCard);
window.customCards ??= [];
if(!window.customCards.some(card=>card.type==='vidon-remote-card')) window.customCards.push({type:'vidon-remote-card',name:'威动播放器遥控卡',description:'常用六键与完整遥控器弹窗',preview:true});

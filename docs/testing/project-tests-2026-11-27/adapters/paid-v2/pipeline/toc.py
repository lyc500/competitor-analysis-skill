"""Generated report navigation: desktop sidebar and mobile drawer."""
from html import escape

def render_toc(plan):
    groups=[]
    for number,typ in enumerate(plan['types'],1):
        cases=''.join(f'<li><a data-toc-link href="#case-{case["id"]}">{escape(case["title"])}</a></li>' for case in typ['cases'])
        groups.append(f'<section class="toc-group"><a class="toc-type" data-toc-link href="#{typ["id"]}"><span class="toc-number">{number:02d}</span>{escape(typ["name"])}</a><ul>{cases}</ul></section>')
    return ('<a class="skip-content" href="#report-top">跳到报告正文</a>'
        '<div class="mobile-toc-bar"><button type="button" id="toc-toggle" aria-expanded="false" aria-controls="report-toc">☰ 目录</button><span>付费玩法探索 · V2</span></div>'
        '<button type="button" class="toc-backdrop" id="toc-backdrop" aria-label="关闭目录遮罩" tabindex="-1" hidden></button>'
        '<aside class="report-toc" id="report-toc" aria-label="报告目录"><div class="toc-heading"><div><strong>报告目录</strong><p>付费关联与参与门槛</p></div><button type="button" id="toc-close" aria-label="关闭目录">×</button></div>'
        '<nav aria-label="报告章节与竞品目录"><a class="toc-overview" data-toc-link href="#report-top">结论与建议</a>'
        +''.join(groups)+'<div class="toc-footer"><a data-toc-link href="#cross-case">参与门槛对比</a><a data-toc-link href="#live-opportunities">优先试验方向</a><a data-toc-link href="#source-audit">来源与覆盖边界</a></div></nav></aside>')

CSS='''
body{--toc-width:264px;--toc-gap:24px}
main{width:calc(100% - var(--toc-width) - var(--toc-gap));max-width:1440px;margin:0 auto 0 calc(var(--toc-width) + var(--toc-gap));padding:34px 28px 70px}
.report-toc{position:fixed;inset:0 auto 0 0;width:var(--toc-width);background:#fff;border-right:1px solid #dce4ed;z-index:30;display:flex;flex-direction:column;overflow:hidden;padding:24px 14px 22px}
.toc-heading{display:flex;flex-shrink:0;justify-content:space-between;align-items:center;padding:0 10px 16px;border-bottom:1px solid #e3e9f0;margin-bottom:12px}
.toc-heading strong{font-size:18px;color:#243e59}.toc-heading p{margin:2px 0 0;font-size:12px;color:#718197}
.report-toc nav{display:block;margin:0;min-height:0;overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin}.report-toc nav a{display:block;border:0;border-radius:6px;background:transparent;text-decoration:none;color:#56677b;font-size:12px;line-height:1.5;padding:7px 10px;overflow-wrap:anywhere}
.report-toc nav a:hover{background:#f0f4f8;color:#244e78}.report-toc nav a[aria-current="location"]{background:#e7f0fa;color:#184f80;font-weight:650;box-shadow:inset 3px 0 #4678a7}
.report-toc nav .toc-type{font-size:12px;font-weight:650;color:#283f59;margin-top:14px;display:flex;gap:7px;align-items:baseline;padding-left:8px}
.toc-number{font-size:10px;color:#8b9bb0;font-variant-numeric:tabular-nums;flex:none}.toc-group ul{list-style:none;padding:0 0 0 13px;margin:3px 0 0 13px;border-left:1px solid #e6ebf1}.toc-group li{margin:0}
.toc-group .toc-parent-current{color:#1b5a91!important}.toc-footer{border-top:1px solid #e3e9f0;margin-top:18px;padding-top:10px}
#toc-close,.mobile-toc-bar,.toc-backdrop{display:none}.skip-content{position:fixed;top:8px;left:8px;z-index:60;transform:translateY(-160%);background:#fff;padding:10px 14px;border:2px solid #4678a7;border-radius:6px}.skip-content:focus{transform:none}
@media(min-width:1025px) and (max-width:1440px){main .steps{grid-template-columns:repeat(3,minmax(0,1fr))}main .flow-step:nth-child(4n)::after{display:block}main .flow-step:nth-child(3n)::after{display:none}main .case-costs{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:1024px){
 main{width:100%;margin:0 auto;padding-top:24px}.mobile-toc-bar{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:13px;padding:10px 18px;border-bottom:1px solid #dce4ed;background:#f8fafdf5;backdrop-filter:blur(10px)}
 .mobile-toc-bar button{border:1px solid #cad6e4;border-radius:6px;background:white;padding:7px 12px;color:#2a4c6c;font:inherit;font-size:13px;font-weight:600;line-height:1.5;cursor:pointer}.mobile-toc-bar span{font-size:12px;color:#687b91}
 .report-toc{width:min(320px,86vw);transform:translateX(-100%);visibility:hidden;transition:transform .18s ease;padding-top:18px}
 .toc-is-open .report-toc{transform:translateX(0);visibility:visible}.toc-is-open{overflow:hidden}.toc-is-open .toc-backdrop{display:block;position:fixed;inset:0;border:0;padding:0;background:#15263b66;z-index:25}
 #toc-close{display:block;border:0;background:#edf2f7;color:#44617c;border-radius:6px;font-size:23px;width:34px;height:34px;cursor:pointer}
 section,article,li,.type-section,.case-block,#report-top,#source-audit{scroll-margin-top:76px}.report-toc nav a{font-size:13px;padding-top:8px;padding-bottom:8px}
}
@media(prefers-reduced-motion:reduce){.report-toc{transition:none}}
@media print{.report-toc,.mobile-toc-bar,.toc-backdrop,.skip-content{display:none!important}main{width:100%;margin:0;padding:0}}
'''

JS='''
(()=>{
 const toc=document.getElementById('report-toc'),toggle=document.getElementById('toc-toggle'),close=document.getElementById('toc-close'),backdrop=document.getElementById('toc-backdrop'),mobile=matchMedia('(max-width:1024px)');
 const links=[...toc.querySelectorAll('[data-toc-link]')],targets=links.map(link=>document.getElementById(link.hash.slice(1))).filter(Boolean);
 function setOpen(open,returnFocus=false){document.body.classList.toggle('toc-is-open',open);toggle.setAttribute('aria-expanded',String(open));backdrop.hidden=!open;toc.inert=mobile.matches&&!open;if(open)requestAnimationFrame(()=>close.focus());else if(returnFocus)toggle.focus()}
 toggle.addEventListener('click',()=>setOpen(toggle.getAttribute('aria-expanded')!=='true'));
 close.addEventListener('click',()=>setOpen(false,true));backdrop.addEventListener('click',()=>setOpen(false,true));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.body.classList.contains('toc-is-open')){setOpen(false,true);e.preventDefault()}if(e.key==='Tab'&&mobile.matches&&document.body.classList.contains('toc-is-open')){const focusable=[close,...links];if(e.shiftKey&&document.activeElement===focusable[0]){focusable.at(-1).focus();e.preventDefault()}else if(!e.shiftKey&&document.activeElement===focusable.at(-1)){focusable[0].focus();e.preventDefault()}}});
 function update(){let current=targets[0];for(const target of targets){if(target.getBoundingClientRect().top<Math.min(innerHeight*.25,140))current=target;else break}if(scrollY+innerHeight>=document.documentElement.scrollHeight-4)current=targets.at(-1);for(const link of links){if(link.hash==='#'+current.id)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current')}toc.querySelectorAll('.toc-parent-current').forEach(e=>e.classList.remove('toc-parent-current'));const active=toc.querySelector('[aria-current]');active?.closest('.toc-group')?.querySelector('.toc-type')?.classList.add('toc-parent-current')}
 let queued=false;function queue(){if(queued)return;queued=true;requestAnimationFrame(()=>{queued=false;update()})}
 links.forEach(link=>link.addEventListener('click',()=>{const destination=document.getElementById(link.hash.slice(1));if(destination?.tagName==='DETAILS')destination.open=true;if(mobile.matches){setOpen(false);const target=document.getElementById(link.hash.slice(1));target?.setAttribute('tabindex','-1');target?.focus({preventScroll:true})}queue()}));
 mobile.addEventListener('change',()=>{setOpen(false);queue()});addEventListener('scroll',queue,{passive:true});addEventListener('hashchange',queue);addEventListener('resize',queue);new ResizeObserver(queue).observe(document.querySelector('main'));setOpen(false);queue();
})();
'''

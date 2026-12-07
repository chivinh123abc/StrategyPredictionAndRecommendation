import {useEffect,useLayoutEffect,useRef,useState} from 'react'
import {request} from './api'

import './schedule.css'

const periods = {upcoming:'Sắp đấu', running:'Đang đấu', past:'Đã diễn ra'} as const
type Period = keyof typeof periods
type Fixture = {id:number;games?:{id:number;number:number|null;winner:string|null;forfeit:boolean;start:string|null}[];league_id?:number|null;name:string|null;teams:(string|null)[];codes?:(string|null)[];stage?:string|null;logos:(string|null)[];scores:[number,number]|null;status:string|null;league:string|null;start:string|null;format:number|null}
type Feed = {status:'ok'|'unconfigured'|'unavailable'|'stale';updated?:string;total?:number|null;matches:Fixture[]}
const clock = new Intl.DateTimeFormat('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',dateStyle:'medium',timeStyle:'short'})
const day = new Intl.DateTimeFormat('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',weekday:'long',day:'numeric',month:'long',year:'numeric'})
const hour = new Intl.DateTimeFormat('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',hour:'2-digit',minute:'2-digit'})
function when(value:string|null){
  const time=value ? Date.parse(value) : NaN
  return Number.isFinite(time)?clock.format(time):'Chờ công bố giờ'
}

function MatchCard({match:m,focusRef}:{match:Fixture;focusRef?:React.Ref<HTMLElement>}){
  const time = Date.parse(m.start || '')
  const live = m.status === 'running'
  const finished = m.status === 'finished'
  return <div><article className="fixture-card" ref={focusRef}>
    <header><strong>{Number.isFinite(time) ? hour.format(time) : 'Chờ giờ'}</strong></header>
    <div className="fixture-pair" data-scored={Boolean(m.scores)}>
    {[0,1].map(i=>{
      const name=m.teams[i] || 'Chờ xác nhận'
      const leading=m.scores && m.scores[i]>m.scores[1-i]
      return <div className="fixture-team" key={i}>
        <span className="fixture-emblem" aria-hidden="true">{m.teams[i] ? name.split(/\s+/).slice(0,2).map(word=>word[0]).join('').toUpperCase() : '?'}
          {m.logos?.[i] && <img key={m.logos[i]} src={m.logos[i]!} alt="" loading="lazy" onError={e=>{e.currentTarget.hidden=true}}/>}</span>
        <strong title={name} aria-label={name}>{m.codes?.[i] || name}</strong>
        {m.scores && <b className={leading?'leading':''} aria-label={m.scores[i]+' ván thắng'}>{m.scores[i]}</b>}
      </div>
    })}</div>
    <div className="fixture-competition"><strong>{m.league || 'Chờ xác nhận giải'}</strong>
      {[m.stage,m.format && 'BO'+m.format,!m.teams.length && m.name].filter(Boolean).join(' · ')}</div>
    <footer className={live?'fixture-live':''}>{live?'Đang đấu':finished?'Đã kết thúc':m.status==='canceled'?'Đã hủy':m.status==='postponed'?'Đã hoãn':m.status==='not_started'?'Sắp đấu':'Chờ xác nhận trạng thái'}
      {(finished || live) && !m.scores && ' · Chờ cập nhật tỷ số'}</footer>
  </article>
  {m.games?.length ? <details className="fixture-games"><summary>Xem {m.games.length} ván</summary>
    <ul>{m.games.map(g=><li key={g.id}><strong>Ván {g.number??'—'}</strong>
      <span>{g.winner?g.winner+' thắng':'Chưa có tên đội thắng'}{g.forfeit?' · Xử thắng':''}</span>
      {g.start&&<small>{when(g.start)}</small>}</li>)}</ul></details>:null}</div>
}

type Mode = Period | 'timeline'
type League = {id:number;name:string}
type Filters = {selected:League[];setSelected:(v:League[])=>void;year:string;setYear:(y:string)=>void}
type LoadedPage = Feed & {has_more?:boolean;page:number}
const dateKey = new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'})

export default function Schedule(){
  const [mode,setMode]=useState<Mode>('timeline')
  const [revision,refresh]=useState(0)
  const [selected,setSelected]=useState<League[]>([])
  const [year,setYear]=useState('')
  return <ScheduleView key={[mode,revision,year,...selected.map(l=>l.id)].join(':')} mode={mode} switchMode={setMode}
    selected={selected} setSelected={setSelected} year={year} setYear={y=>{setYear(y);if(y && Number(y)<new Date().getFullYear())setMode('past')}} refresh={()=>refresh(v=>v+1)}/>
}

function ScheduleView({mode,switchMode,refresh,selected,setSelected,year,setYear}:Filters & {mode:Mode;switchMode:(m:Mode)=>void;refresh:()=>void}){
  const [feeds,setFeeds]=useState<Partial<Record<Period,LoadedPage>>>({})
  const [search,setSearch]=useState('')
  const [found,setFound]=useState<League[]>([])
  const [searchStatus,setSearchStatus]=useState('')
  useEffect(()=>{
    const c=new AbortController()
    setFound([]);setSearchStatus('')
    if(!search.trim()) return
    const timer=setTimeout(async ()=>{
      try{
        const data=await request<{status:string;leagues:League[]}>('/schedule/leagues?name='+encodeURIComponent(search.trim()),undefined,c.signal)
        if(!c.signal.aborted){setFound(data.leagues);setSearchStatus(data.status==='ok'?(data.leagues.length?'':'Chưa tìm thấy giải.'):'Chưa lấy được danh mục giải.')}
      }catch{if(!c.signal.aborted)setSearchStatus('Chưa lấy được danh mục giải.')}
    },250)
    return ()=>{clearTimeout(timer);c.abort()}
  },[search])
  const [loading,setLoading]=useState(true)
  const [busy,setBusy]=useState<Period|null>(null)
  const [failed,setFailed]=useState<Period|null>(null)
  const viewport=useRef<HTMLDivElement>(null)
  const spinner=useRef<HTMLSpanElement>(null)
  useLayoutEffect(()=>{
    const icon=spinner.current, box=viewport.current, edge=icon?.parentElement
    if(!icon || !box || !edge) return
    const position=()=>{
      const slot=edge.getBoundingClientRect(), frame=box.getBoundingClientRect()
      const top=Math.max(slot.top,frame.top,0)
      const bottom=Math.min(slot.bottom,frame.bottom,window.innerHeight)
      const height=Math.max(0,bottom-top)
      icon.style.top=(top-slot.top+height/2)+'px'
      icon.style.setProperty('--ring-scale',String(Math.min(1,height/(icon.offsetWidth+6))))
      icon.style.visibility=height>0?'visible':'hidden'
    }
    position()
    const resize=new ResizeObserver(position)
    resize.observe(edge);resize.observe(box)
    window.addEventListener('scroll',position,true)
    window.addEventListener('resize',position)
    return ()=>{
      resize.disconnect()
      window.removeEventListener('scroll',position,true)
      window.removeEventListener('resize',position)
    }
  },[busy])
  const matchNode=useRef<HTMLElement>(null)
  const anchor=useRef<{node:Element;top:number}|null>(null)
  const initial=useRef(true)
  const lastOffset=useRef(0)
  const touchPoint=useRef<{x:number;y:number}|null>(null)
  const retryAfter=useRef<Partial<Record<Period,number>>>({})
  const pending=useRef(false)
  const prepared=useRef(new Map<Period,{page:number;result:Promise<LoadedPage>}>())
  const controller=useRef<AbortController|null>(null)
  const today=dateKey.format(new Date())
  const timeline=mode==='timeline'
  async function read(period:Period,page:number,signal:AbortSignal):Promise<LoadedPage>{
    try{
      const params=new URLSearchParams({period,page:String(page)})
      selected.forEach(l=>params.append('league_id',String(l.id)))
      if(year) params.set('year',year)
      const feed=await request<Feed & {has_more?:boolean}>('/schedule?'+params,undefined,signal)
      return {...feed,page}
    }catch{return {page,status:'unavailable',matches:[]}}
  }
  useEffect(()=>{
    const c=new AbortController()
    controller.current=c
    const sources:Period[]=mode==='timeline'?['past','upcoming','running']:[mode]
    Promise.all(sources.map(async p=>[p,await read(p,1,c.signal)] as const)).then(entries=>{
      if(!c.signal.aborted){setFeeds(Object.fromEntries(entries));setLoading(false)}
    })
    return ()=>c.abort()
  },[mode])

  function centerMatch(){
    const box=viewport.current, node=matchNode.current
    if(box && node){
      const row=node.getBoundingClientRect()
      box.scrollTop+=row.top-box.getBoundingClientRect().top+(row.height-box.clientHeight)/2
      lastOffset.current=box.scrollTop
    }
  }
  useLayoutEffect(()=>{
    if(loading) return
    if(initial.current){
      initial.current=false
      if(timeline) centerMatch()
    }else if(anchor.current){
      const {node,top}=anchor.current
      if(node.isConnected && viewport.current){
        viewport.current.scrollTop+=node.getBoundingClientRect().top-top
        lastOffset.current=viewport.current.scrollTop
      }
      anchor.current=null
    }
  },[feeds,loading,timeline])

  function nextPage(period:Period,page:number,signal:AbortSignal){
    const entry=prepared.current.get(period)
    if(entry?.page===page) return entry.result
    const result=read(period,page,signal)
    prepared.current.set(period,{page,result})
    return result
  }
  async function more(period:Period,prev:LoadedPage,result:Promise<LoadedPage>,signal:AbortSignal){
    pending.current=true;setBusy(period);setFailed(null)
    const next=await result
    if(signal.aborted) return
    if(next.status==='ok'||next.status==='stale'){
      const box=viewport.current
      if(timeline && period==='past' && box){
        const top=box.getBoundingClientRect().top
        const node=Array.from(box.querySelectorAll('article,h2')).find(el=>el.getBoundingClientRect().bottom>top)
        if(node) anchor.current={node,top:node.getBoundingClientRect().top}
      }
      setFeeds(current=>({...current,[period]:{...next,matches:[...prev.matches,...next.matches]}}))
    }else{
      prepared.current.delete(period)
      retryAfter.current[period]=Date.now()+3000
      setFailed(period)
    }
    pending.current=false;setBusy(null)
  }
  const sources=Object.values(feeds)
  const unique=new Map<number,Fixture>()
  for(const p of ['upcoming','running','past'] as const) for(const m of feeds[p]?.matches || []) unique.set(m.id,m)
  const matches=Array.from(unique.values())
  const options=new Map<number,League>()
  for(const l of [...selected,...found]) options.set(l.id,l)
  if(!search.trim()) for(const m of matches) if(m.league && m.league_id) options.set(m.league_id,{id:m.league_id,name:m.league})
  const leagues=Array.from(options.values()).sort((a,b)=>a.name.localeCompare(b.name))
  const groups=new Map<string,Fixture[]>()
  let nearest:Fixture|undefined
  let nearestDistance=Infinity
  let hasToday=false
  const now=Date.now()
  for(const m of matches.sort((a,b)=>(Date.parse(a.start||'') || Infinity)-(Date.parse(b.start||'') || Infinity))){
    const t=Date.parse(m.start||'')
    const key=Number.isFinite(t)?dateKey.format(t):'unknown'
    const isToday=key===today
    const distance=Math.abs(t-now)
    if((isToday && !hasToday) || (isToday===hasToday && distance<nearestDistance)){
      nearest=m
      nearestDistance=distance
      hasToday=isToday
    }
    if(!groups.has(key)) groups.set(key,[])
    groups.get(key)!.push(m)
  }
  const dates=Array.from(groups.keys()).sort()
  if(mode==='past') dates.reverse()
  function loadNearEdge(box:HTMLDivElement,delta:number){
    if(initial.current || pending.current || busy || !delta || (delta<0 && !timeline)) return
    const period=timeline?(delta<0?'past':'upcoming'):mode
    const prev=feeds[period], signal=controller.current?.signal
    const remaining=delta<0?box.scrollTop:box.scrollHeight-box.clientHeight-box.scrollTop
    if(!prev?.has_more || !signal || signal.aborted || remaining>3*box.clientHeight || Date.now()<(retryAfter.current[period]||0)) return
    const result=nextPage(period,prev.page+1,signal)
    if(remaining<=box.clientHeight) void more(period,prev,result,signal)
  }
  const edgeStatus=(period:Period)=><div className="fixture-load-status" aria-live="polite">
    {busy===period?<span ref={spinner} className="fixture-spinner" role="img" aria-label="Đang tải thêm trận"/>:failed===period?<span className="fixture-load-error">Chưa lấy được trang tiếp theo. Cuộn tiếp để thử lại.</span>:null}
  </div>
  const renderDay=(key:string)=><section className="fixture-day" key={key}>
    <h2>{key===today?'Hôm nay · ':''}{key==='unknown'?'Chờ công bố ngày':day.format(new Date(key+'T12:00:00+07:00'))}</h2>
    <div>{groups.get(key)!.map(m=><MatchCard key={m.id} match={m} focusRef={m.id===nearest?.id?matchNode:undefined}/>)}</div></section>
  return <main className="portal fixture-page"><header className="fixture-head"><div><h1>Lịch thi đấu</h1><p>Lịch và kết quả LMHT · Giờ Việt Nam (UTC+7)</p></div>
    <a href="#explore">Tra từng ván đã đấu · Oracle’s Elixir →</a></header>
    <div className="fixture-tools"><div role="group" aria-label="Trạng thái trận">{Object.entries({timeline:'Dòng thời gian',...periods}).map(([key,label])=>
      <button key={key} aria-pressed={mode===key} onClick={()=>switchMode(key as Mode)}>{label}</button>)}</div>
    <select aria-label="Năm thi đấu" value={year} onChange={e=>setYear(e.target.value)}><option value="">Tất cả năm</option>
      {Array.from({length:new Date().getFullYear()-2011+2},(_,i)=>new Date().getFullYear()+1-i).map(y=><option key={y}>{y}</option>)}</select>
    <details className="fixture-filter"><summary>{selected.length ? selected.map(l=>l.name).join(', ') : 'Tất cả giải đấu'}</summary>
      <div><button onClick={()=>setSelected([])}>Tất cả giải đấu</button>
        <input type="search" aria-label="Tìm giải đấu" placeholder="Tìm giải đấu" maxLength={100} value={search} onChange={e=>setSearch(e.target.value)}/>
        {searchStatus&&<small>{searchStatus}</small>}
        {leagues.map(league=><label key={league.id}><input type="checkbox" checked={selected.some(l=>l.id===league.id)}
          onChange={e=>setSelected(e.target.checked?[...selected,league]:selected.filter(l=>l.id!==league.id))}/>{league.name}</label>)}</div></details>
    {timeline&&<button onClick={centerMatch} disabled={loading||!nearest}>{hasToday?'Về hôm nay':'Về trận gần nhất'}</button>}
    <button disabled={loading} onClick={refresh}>Tải lại</button></div>
    {loading?<p role="status">Đang lấy lịch…</p>:<>
    {sources.some(f=>f.status==='unconfigured')&&<p>Trang chưa kết nối PandaScore.</p>}
    {sources.some(f=>f.status==='unavailable')&&<p role="status">Chưa lấy được một phần lịch từ PandaScore. Hãy thử tải lại.</p>}
    {sources.some(f=>f.status==='stale')&&<p role="status">Nguồn đang gián đoạn. Đang hiển thị dữ liệu đã lưu.</p>}
    {!dates.length && sources.some(f=>f.status==='ok') && <p role="status">{mode==='running'?'Hiện chưa có trận đang đấu.':'Chưa có trận phù hợp trong lịch đã tải.'}</p>}
    <div className="fixture-scroll" data-timeline={timeline} ref={viewport} tabIndex={0} aria-label="Danh sách trận theo ngày" role="region"
    onWheel={e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)) loadNearEdge(e.currentTarget,e.deltaY)}}
    onTouchStart={e=>{const t=e.touches[0];touchPoint.current={x:t.clientX,y:t.clientY}}}
    onTouchMove={e=>{
      const prev=touchPoint.current,t=e.touches[0]
      if(prev && Math.abs(prev.y-t.clientY)>Math.abs(prev.x-t.clientX)) loadNearEdge(e.currentTarget,prev.y-t.clientY)
      touchPoint.current={x:t.clientX,y:t.clientY}
    }}
    onKeyDown={e=>{
      if(['ArrowDown','PageDown','End'].includes(e.key)) loadNearEdge(e.currentTarget,1)
      if(['ArrowUp','PageUp','Home'].includes(e.key)) loadNearEdge(e.currentTarget,-1)
    }} onScroll={e=>{
      const box=e.currentTarget
      const delta=box.scrollTop-lastOffset.current
      lastOffset.current=box.scrollTop
      loadNearEdge(box,delta)
    }}>
    {timeline && dates.length>0 && edgeStatus('past')}
    {dates.map(renderDay)}
    {timeline ? dates.length>0 && edgeStatus('upcoming') : feeds[mode]?.has_more && edgeStatus(mode)}
    </div></>}</main>
}

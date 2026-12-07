import {useEffect,useState} from 'react'
import {request} from './api'
import ChampionPortrait from './ChampionPortrait'
import teamLogos from './team-logos.json'
import type {Champion,Role} from './types'
import './portal.css'

export const pages = {home:'Trang chủ',schedule:'Lịch thi đấu',explore:'Khám phá đấu giải',champions:'Tướng',teams:'Đội tuyển',pro:'Đấu giải · Draft',rank:'Rank · Đối đầu',library:'Thư viện'} as const
export type Page = keyof typeof pages
const roles:Record<Role,string> = {top:'Đường trên',jng:'Rừng',mid:'Đường giữa',bot:'Đường dưới',sup:'Hỗ trợ'}
type Entry = Champion & {picks:number;bans:number;wins:number}
type Club = {name:string;games:number;wins:number;leagues:string[];picks:[string,number][];
  recent:{id:string;date:string;league:string;opponent:string|null;won:boolean}[]}
type YearStats = {games:number} & Record<'wins'|'picks'|'bans',Record<string,number>>
type Summary = {games:number;regions:{code:string;games:number}[];years:Record<string,YearStats>;patches:Record<string,Record<string,YearStats>>;leagues:number;champions:Entry[];teams:Club[];
  latest:{date:string;league:string;sides:Record<'blue'|'red',{team:string}>}|null}
const fmt=(n:number)=>n.toLocaleString('vi-VN')
const rate=(n:number,d:number)=>d?(100*n/d).toLocaleString('vi-VN',{maximumFractionDigits:1})+'%':'Chưa có mẫu'
const resources=[
  ['gold','Chênh lệch vàng','Phân phối chênh lệch vàng cho thấy độ phân tán và cả hai chiều dẫn trước.'],
  ['lanes','Kinh tế theo vị trí','Boxplot dùng trung vị và khoảng tứ phân vị để so sánh các nhóm vị trí.'],
  ['roc','Đánh giá mô hình','Đường ROC thể hiện sự đánh đổi giữa tỷ lệ dương tính đúng và dương tính giả khi đổi ngưỡng dự đoán.']
] as const

function Library(){
  const [figure,setFigure]=useState(0)
  const [id,title,caption]=resources[figure]
  return <main className="portal"><h1>Thư viện phân tích</h1><p className="intro">Biểu đồ và báo cáo từ quy trình phân tích dữ liệu của nhóm.</p>
    <div className="library-layout"><section className="panel"><h2>Biểu đồ nghiên cứu</h2><div className="portal-tools">{resources.map((r,i)=><button key={r[0]} aria-pressed={i===figure} onClick={()=>setFigure(i)}>{r[1]}</button>)}</div>
    <figure><a href={'/api/library/'+id} target="_blank" rel="noreferrer"><img src={'/api/library/'+id} alt={title}/></a><figcaption>{caption}</figcaption></figure></section>
    <aside className="panel"><h2>Từ dữ liệu đến gợi ý</h2><ol><li>Thu thập trận đấu giải từ Oracle’s Elixir và dữ liệu Rank qua Riot API.</li><li>Kiểm tra mã ván, hai phe và số đo bị thiếu trước khi tổng hợp bằng SQL và Pandas.</li><li>So sánh phân bố, kiểm định giả thuyết và đánh giá mô hình trên tập ván giữ riêng.</li><li>Đưa lịch sử thi đấu và độ bất định vào phần giải thích ban/pick.</li></ol><a className="portal-link" href="/api/library/report" download>Tải báo cáo Word ↓</a></aside></div></main>
}

function Home({data}:{data:Summary}){
  const leaders=[...data.champions].filter(c=>c.picks>0).sort((a,b)=>b.picks-a.picks||a.label.localeCompare(b.label)).slice(0,8)
  const match=data.latest
  return <main className="portal"><header className="portal-hero"><div><span className="portal-kicker">DRAFT LAB / LMHT</span><h1>Lịch sử thi đấu<br/>và bàn cấm chọn.</h1><p>Khám phá tướng, đội tuyển và từng ván đấu. Dùng chính dữ liệu đó để chuẩn bị cho lượt draft tiếp theo.</p>
    <div className="portal-tools"><a className="portal-link" href="#explore">Khám phá dữ liệu →</a><a href="#schedule">Lịch thi đấu →</a><a href="#pro">Mở bàn draft →</a></div></div>
    <div className="hero-lineup"><h2>Được chọn nhiều nhất</h2><div>{leaders.map(c=><a href={'#champions/'+encodeURIComponent(c.name)} key={c.name}><img src={c.image} alt=""/><strong>{c.label}</strong><small>{fmt(c.picks)} ván · Thắng {rate(c.wins,c.picks)}</small></a>)}</div></div></header>
    <div className="explore-stats">{[[data.games,'Ván đấu giải'],[data.teams.length,'Đội tuyển'],[data.leagues,'Giải đấu'],[data.champions.length,'Tướng trong danh mục']].map(([n,label])=><div key={label}><strong>{fmt(Number(n))}</strong><small>{label}</small></div>)}</div>
    <div className="portal-cards">{([['teams','Hồ sơ đội tuyển','Xem đội đã chơi ở giải nào và thường chọn những tướng nào.'],['rank','Tra kèo Rank','So sánh số trận, tỷ lệ thắng và chênh vàng theo vị trí.'],['library','Thư viện phân tích','Xem biểu đồ, cách xử lý dữ liệu và tải báo cáo.']] as const).map(([id,title,desc])=><a href={'#'+id} key={id}><h2>{title} ↗</h2><p>{desc}</p></a>)}</div>
    {match&&<div className="portal-recent"><span>Ván mới nhất trong kho · {match.league} · {match.date}</span><a href="#explore">{match.sides.blue.team} gặp {match.sides.red.team} →</a></div>}</main>
}

const searchName=(value:string)=>value.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')

type ChampionHistory = {
  teams:{name:string;picks:number;wins:number}[]
  recent:{id:string;date:string;league:string;patch:string;team:string;opponent:string|null;won:boolean}[]
}

function ChampionEvidence({name,year,patch,region}:{name:string;year:string;patch:string;region:string}){
  const [history,setHistory]=useState<ChampionHistory|null>(null)
  const [error,setError]=useState(false)
  const [attempt,setAttempt]=useState(0)
  useEffect(()=>{
    const controller=new AbortController()
    setError(false)
    const params=new URLSearchParams({year,patch,region})
    request<ChampionHistory>('/champions/'+encodeURIComponent(name)+'/history?'+params,undefined,controller.signal)
      .then(result=>{if(!controller.signal.aborted)setHistory(result)})
      .catch(()=>{if(!controller.signal.aborted)setError(true)})
    return ()=>controller.abort()
  },[name,year,patch,region,attempt])
  if(error)return <p role="status">Chưa tải được lịch sử. <button onClick={()=>setAttempt(n=>n+1)}>Thử lại</button></p>
  if(!history)return <p role="status">Đang tải lịch sử…</p>
  if(!history.recent.length)return <p>Chưa có đội chọn tướng trong bộ lọc này.</p>
  return <div className="champion-evidence">
    <section><h2>Đội chọn nhiều nhất</h2><ol>{history.teams.map(t=><li key={t.name}>
      <a href={'#teams/'+encodeURIComponent(t.name)}>{t.name}</a>
      <span>{fmt(t.picks)} ván · Thắng {rate(t.wins,t.picks)}</span>
    </li>)}</ol></section>
    <section><h2>Ván được chọn gần nhất</h2><ul>{history.recent.map(g=><li key={g.id}>
      <div><small>{g.date} · {g.league}{g.patch&&' · '+g.patch}</small><strong>{g.team} <small>gặp</small> {g.opponent||'Chưa rõ đội'}</strong></div>
      <b className={g.won?'won':'lost'}>{g.won?'Thắng':'Thua'}</b>
    </li>)}</ul></section>
  </div>
}

const regionLabels:Record<string,string>={LCK:'Hàn Quốc · LCK',LPL:'Trung Quốc · LPL',LCP:'Châu Á–Thái Bình Dương · LCP',INTERNATIONAL:'Quốc tế',WLDS:'Quốc tế · Worlds',MSI:'Quốc tế · MSI',EWC:'Quốc tế · EWC'}

function Champions({data:all,entity}:{data:Summary;entity:string}){
  const [region,setRegion]=useState('ALL')
  const [regional,setRegional]=useState<{code:string;data:Summary}|null>(null)
  const [error,setError]=useState('')
  const [attempt,setAttempt]=useState(0)
  const [query,setQuery]=useState('')
  const [role,setRole]=useState('')
  const [sort,setSort]=useState('picks')
  const [year,setYear]=useState('')
  const [patch,setPatch]=useState('')
  useEffect(()=>{
    if(region==='ALL')return
    const controller=new AbortController()
    request<Summary>('/site?region='+encodeURIComponent(region),undefined,controller.signal)
      .then(result=>{if(!controller.signal.aborted){
        setRegional({code:region,data:result})
        setYear(y=>result.years[y]?y:'')
        setPatch(id=>{const [y,v]=id.split('/');return result.patches[y]?.[v]?id:''})
      }})
      .catch(e=>{if(!controller.signal.aborted)setError(e.message)})
    return ()=>controller.abort()
  },[region,attempt])
  const regionFilter=<label>Khu vực<select value={region} onChange={e=>{setError('');setRegion(e.target.value)}}><option value="ALL">Tất cả khu vực</option>{all.regions?.map(r=><option key={r.code} value={r.code}>{regionLabels[r.code]??r.code} · {fmt(r.games)} ván</option>)}</select></label>
  const data=region==='ALL'?all:regional?.code===region?regional.data:null
  if(!data)return <main className="portal champion-page"><div className="champion-tools">{regionFilter}</div><p role="status">{error?<>{error} <button onClick={()=>{setError('');setAttempt(n=>n+1)}}>Thử lại</button></>:'Đang tải dữ liệu khu vực…'}</p></main>
  const periods=Object.entries(data.patches??{}).filter(([y])=>!year||y===year)
    .flatMap(([y,items])=>Object.entries(items).map(([version,stats])=>({id:y+'/'+version,year:y,version,stats})))
    .sort((a,b)=>b.id.localeCompare(a.id,'vi',{numeric:true}))
  const selected=periods.find(p=>p.id===patch)
  const stats=selected?.stats??data.years?.[year]
  const games=stats?.games??data.games
  const champions=stats?data.champions.map(c=>({...c,picks:stats.picks[c.name]??0,bans:stats.bans[c.name]??0,wins:stats.wins[c.name]??0})):data.champions
  const periodFilters=<>
    {regionFilter}
    <label>Năm<select value={year} onChange={e=>{setYear(e.target.value);setPatch('')}}><option value="">Tất cả năm</option>{Object.keys(data.years??{}).sort().reverse().map(y=><option value={y} key={y}>{y} · {fmt(data.years[y].games)} ván</option>)}</select></label>
    <label>Patch<select value={patch} onChange={e=>setPatch(e.target.value)}><option value="">Tất cả patch</option>{periods.map(p=><option key={p.id} value={p.id}>{p.version} · {fmt(p.stats.games)} ván</option>)}</select></label>
  </>
  if(entity){
    const c=champions.find(item=>item.name===entity)
    return <main className="portal champion-page"><a className="portal-back" href="#champions">← Danh mục tướng</a>
      {c?<section className="profile champion-profile"><header><ChampionPortrait name={c.label} image={c.image}/>
        <div><h1>{c.label}</h1><div className="champion-roles">{c.roles.map(r=><span key={r}>{roles[r]}</span>)}</div></div></header>
        <div className="champion-tools profile-period">{periodFilters}</div>
        <h2>Thống kê đấu giải <small>{fmt(games)} ván trong bộ lọc</small></h2>
        <dl><div><dt>Ván được chọn</dt><dd>{fmt(c.picks)}</dd></div><div><dt>Ván bị cấm</dt><dd>{fmt(c.bans)}</dd></div>
        <div><dt>Tỷ lệ thắng khi chọn</dt><dd>{rate(c.wins,c.picks)}</dd></div></dl>
        {c.picks>0&&<div className="champion-record"><span>{fmt(c.wins)} thắng</span><span>{fmt(c.picks-c.wins)} thua</span>
          <div aria-hidden="true"><i style={{width:100*c.wins/c.picks+'%'}}/></div></div>}
        <ChampionEvidence key={JSON.stringify([c.name,year,patch,region])} name={c.name} year={selected?.year??year} patch={selected?.version??''} region={region}/>
        <h2 className="patch-heading">Phong độ theo patch</h2>
        <div className="patch-history"><table><thead><tr><th>Patch</th><th>Ván chọn</th><th>Ván cấm</th><th>Tỷ lệ thắng</th></tr></thead><tbody>
          {(selected?[selected]:periods).map(p=><tr key={p.id}><th scope="row">{p.version}<small>{p.year}</small></th><td>{fmt(p.stats.picks[c.name]??0)}</td><td>{fmt(p.stats.bans[c.name]??0)}</td><td>{rate(p.stats.wins[c.name]??0,p.stats.picks[c.name]??0)}</td></tr>)}
        </tbody></table></div></section>:<h1>Không tìm thấy tướng</h1>}</main>
  }
  const term=searchName(query)
  const matches=champions.filter(c=>searchName(c.label).includes(term)||searchName(c.name).includes(term))
  const roleOptions=Object.entries(roles).map(([id,label])=>({id,label,count:matches.filter(c=>c.roles.includes(id as Role)).length}))
  const entries=matches.filter(c=>!role||c.roles.includes(role as Role))
  const sortValue=(c:Entry)=>sort==='picks'?c.picks:sort==='bans'?c.bans:sort==='winrate'?(c.picks?c.wins/c.picks:-1):0
  entries.sort((a,b)=>sortValue(b)-sortValue(a)||a.label.localeCompare(b.label,'vi'))
  return <main className="portal champion-page"><header className="champion-head"><h1>Danh mục tướng</h1><span>{fmt(games)} ván đấu giải</span></header>
    <div className="champion-tools"><label>Tìm theo tên<input type="search" placeholder="Tên tướng" value={query} onChange={e=>setQuery(e.target.value)}/></label>
      {periodFilters}
      <label>Vị trí<select value={role} onChange={e=>setRole(e.target.value)}><option value="">Tất cả vị trí</option>{roleOptions.filter(r=>r.count||r.id===role).map(r=><option key={r.id} value={r.id}>{r.label} · {fmt(r.count)} tướng</option>)}</select></label>
      <label>Sắp xếp<select value={sort} onChange={e=>setSort(e.target.value)}><option value="picks">Được chọn nhiều nhất</option><option value="bans">Bị cấm nhiều nhất</option><option value="winrate">Tỷ lệ thắng cao nhất</option><option value="name">Tên A–Z</option></select></label></div>
    <p className="champion-count" aria-live="polite">{fmt(entries.length)} tướng</p>
    <div className="champion-list">{entries.map(c=><a key={c.name} href={'#champions/'+encodeURIComponent(c.name)}>
      <header><ChampionPortrait name={c.label} image={c.image}/><div><strong>{c.label}</strong><small>{c.roles.map(r=>roles[r]).join(' · ')||'Chưa ghi nhận vị trí'}</small></div></header>
      <div className="champion-numbers"><span className="champion-winrate">Tỷ lệ thắng<b>{rate(c.wins,c.picks)}</b></span><span>Ván đã chơi<b>{fmt(c.picks)}</b></span><span>Ván cấm<b>{fmt(c.bans)}</b></span></div>
    </a>)}</div>
    {!entries.length&&<button onClick={()=>{setQuery('');setRole('');setYear('');setPatch('')}}>Xóa bộ lọc</button>}</main>
}

type PlayerRecord={role:Role;name:string;games:number;wins:number;champions:[string,number][]}

function TeamPlayers({team,year,league,catalog}:{team:string;year:string;league:string;catalog:Entry[]}){
  const [players,setPlayers]=useState<PlayerRecord[]>()
  const [error,setError]=useState('')
  const [retry,setRetry]=useState(0)
  useEffect(()=>{
    const controller=new AbortController()
    const params=new URLSearchParams({year,league})
    request<PlayerRecord[]>('/teams/'+encodeURIComponent(team)+'/players?'+params,undefined,controller.signal)
      .then(rows=>{if(!controller.signal.aborted)setPlayers(rows)})
      .catch(e=>{if(!controller.signal.aborted)setError(e.message)})
    return ()=>controller.abort()
  },[team,year,league,retry])
  return <section className="panel team-players"><h2>Tuyển thủ đã thi đấu</h2>
    {error?<p role="status">{error} <button onClick={()=>{setError('');setRetry(n=>n+1)}}>Thử lại</button></p>:
      !players?<p role="status">Đang tải tuyển thủ…</p>:!players.length?<p>Chưa có dữ liệu tuyển thủ trong bộ lọc này.</p>:
      <div className="player-grid">{players.map(p=><article key={p.role+'/'+p.name}>
        <small>{roles[p.role]}</small><h3>{p.name}</h3>
        <p>{fmt(p.games)} ván · {rate(p.wins,p.games)} thắng</p>
        <ul aria-label="Tướng thường chọn">{p.champions.map(([name,count])=>{
          const c=catalog.find(item=>item.name===name)
          return <li key={name}><a href={'#champions/'+encodeURIComponent(name)}><ChampionPortrait name={name} image={c?.image} small/><span>{c?.label??name}</span><b>{count} ván</b></a></li>
        })}</ul>
      </article>)}</div>}
  </section>
}

const logoByTeam:Record<string,string>=teamLogos
function TeamLogo({name}:{name:string}){
  const [failed,setFailed]=useState('')
  const src=logoByTeam[name]
  return <span className="team-logo" aria-hidden="true">{src&&failed!==src?
    <img src={src} alt="" loading="lazy" onError={()=>setFailed(src)}/>:
    name.split(/\s+/).map(word=>word[0]).join('').slice(0,3).toUpperCase()}</span>
}

function Teams({data,entity}:{data:Summary;entity:string}){
  const [query,setQuery]=useState('')
  const [league,setLeague]=useState('')
  const [year,setYear]=useState('')
  const [sort,setSort]=useState('games')
  const [result,setResult]=useState<{key:string;clubs?:Club[];error?:string}>()
  const [periods,setPeriods]=useState<Record<string,string[]>>({})
  const [retry,setRetry]=useState(0)
  const key=new URLSearchParams({year,league}).toString()
  useEffect(()=>{
    const controller=new AbortController()
    request<{clubs:Club[];periods:Record<string,string[]>}>('/teams/directory?'+key,undefined,controller.signal)
      .then(response=>{if(!controller.signal.aborted){setPeriods(response.periods);setResult({key,clubs:response.clubs})}})
      .catch(e=>{if(!controller.signal.aborted)setResult({key,error:e.message})})
    return ()=>controller.abort()
  },[key,retry])
  const clubs=result?.key===key?result.clubs:undefined
  const leagues=year?(periods[year]??[]):[...new Set(Object.values(periods).flat())].sort()
  const t=clubs?.find(team=>team.name===entity)
  const entries=(clubs??[]).filter(team=>searchName(team.name).includes(searchName(query))).sort((a,b)=>
    (sort==='rate'?b.wins/b.games-a.wins/a.games:0)||b.games-a.games||a.name.localeCompare(b.name))
  return <main className="portal team-page">
    {entity&&<a className="portal-back" href="#teams">← Đội tuyển</a>}
    <header className="champion-head"><h1>{entity&&<TeamLogo name={entity}/>}{entity||'Đội tuyển'}</h1>{clubs&&<span>{entity?t?.leagues.join(' · '):fmt(entries.length)+' đội'}</span>}</header>
    <div className="champion-tools team-tools">
      {!entity&&<label>Tìm theo tên<input type="search" value={query} placeholder="Tên đội tuyển" onChange={e=>setQuery(e.target.value)}/></label>}
      <label>Năm<select value={year} onChange={e=>{const y=e.target.value;setYear(y);if(y&&!periods[y]?.includes(league))setLeague('')}}><option value="">Tất cả năm</option>{Object.keys(periods).sort().reverse().map(y=><option key={y}>{y}</option>)}</select></label>
      <label>Giải đấu<select value={league} onChange={e=>setLeague(e.target.value)}><option value="">Tất cả giải đấu</option>{leagues.map(l=><option key={l}>{l}</option>)}</select></label>
      {!entity&&<label>Sắp xếp<select value={sort} onChange={e=>setSort(e.target.value)}><option value="games">Đấu nhiều nhất</option><option value="rate">Tỷ lệ thắng cao nhất</option></select></label>}
    </div>
    {!clubs?<p role="status">{result?.key===key&&result.error?<>{result.error} <button onClick={()=>{setResult(undefined);setRetry(n=>n+1)}}>Thử lại</button></>:'Đang tải thành tích…'}</p>:
      entity?t?<section className="team-detail">
        <div className="team-totals">{[[fmt(t.games),'Ván đấu'],[fmt(t.wins),'Thắng'],[fmt(t.games-t.wins),'Thua'],[rate(t.wins,t.games),'Tỷ lệ thắng']].map(([v,label])=><div key={label}><small>{label}</small><strong>{v}</strong></div>)}</div>
        <div className="team-columns"><section className="panel"><h2>Tướng thường chọn</h2>{t.picks.map(([name,n])=>{
          const champ=data.champions.find(c=>c.name===name)
          return <a className="club-pick" key={name} href={'#champions/'+encodeURIComponent(name)}><ChampionPortrait name={name} image={champ?.image} small/>{champ?.label??name}<strong>{n} ván</strong></a>})}</section>
        <section className="panel"><h2>Ván gần nhất</h2>{t.recent.map(g=><div className="team-recent" key={g.id}><div><small>{g.date} · {g.league}</small><strong>{g.opponent?'Gặp '+g.opponent:'Chưa rõ đối thủ'}</strong></div><b className={g.won?'victory':''}>{g.won?'Thắng':'Thua'}</b></div>)}</section></div>
        <TeamPlayers key={JSON.stringify([entity,year,league])} team={entity} year={year} league={league} catalog={data.champions}/>
      </section>:<p>Không có ván của đội trong bộ lọc này.</p>:
      entries.length?<div className="directory team-directory">{entries.map(team=><a key={team.name} href={'#teams/'+encodeURIComponent(team.name)}>
        <header><TeamLogo name={team.name}/><strong>{team.name}</strong></header>
        <small>{team.leagues.join(' · ')}</small>
        <div className="team-card-stats"><span>{fmt(team.games)} ván</span><b>{rate(team.wins,team.games)} thắng</b></div></a>)}</div>:<p>Không tìm thấy đội phù hợp.</p>}
  </main>
}

export default function Portal({page,entity}:{page:'home'|'teams'|'champions'|'library';entity:string}){
  const [data,setData]=useState<Summary|null>(null)
  const [error,setError]=useState('')
  const [retry,setRetry]=useState(0)
  useEffect(()=>{
    if(page==='library'||data)return
    const controller=new AbortController()
    setError('')
    request<Summary>('/site',undefined,controller.signal).then(s=>{if(!controller.signal.aborted)setData(s)})
      .catch(e=>{if(!controller.signal.aborted)setError(e.message)})
    return ()=>controller.abort()
  },[page,data,retry])
  if(page==='library')return <Library/>
  if(!data)return <main className="portal" role="status">{error?<>{error} <button onClick={()=>setRetry(retry+1)}>Thử lại</button></>:'Đang đọc kho dữ liệu…'}</main>
  if(page==='champions')return <Champions data={data} entity={entity}/>
  return page==='home'?<Home data={data}/>:<Teams data={data} entity={entity}/>
}

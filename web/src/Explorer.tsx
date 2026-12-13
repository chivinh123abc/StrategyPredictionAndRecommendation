import { useEffect, useState } from 'react'
import { request } from './api'
import ChampionPortrait from './ChampionPortrait'
import type { Catalog } from './types'

const roles = {top:'Trên',jng:'Rừng',mid:'Giữa',bot:'Dưới',sup:'Hỗ trợ'} as const
type Side = { team: string; won: boolean; lineup?:Partial<Record<keyof typeof roles,string>>; picks: (string | null)[] }
type Match = { id: string; date: string; patch: string; league: string; sides: {blue: Side; red: Side} }
type Data = { leagues: string[]; seasons: number[]; games: number; teams: number; patches: number; through: string | null;
  leaders: {picks: [string, number][]}; page: number; pages: number; matches: Match[] }
const format = (n: number) => n.toLocaleString('vi-VN')

function TeamLineup({side,color,icons}:{side:Side;color:'blue'|'red';icons:Map<string,string>}){
  const roster:{label:string;name:string}[]=Object.entries(roles).flatMap(([role,label])=>{
    const name=side.lineup?.[role as keyof typeof roles]
    return name?[{label,name}]:[]
  })
  const known=new Set(roster.map(p=>p.name))
  for(const name of new Set(known.size<5?side.picks:[])){
    if(name && !known.has(name)) roster.push({label:'Chưa rõ vị trí',name})
  }
  return <section className="history-team" data-side={color}>
    <header><div><small>{color==='blue'?'Bên xanh':'Bên đỏ'}</small><h3>{side.team}</h3></div><span>{side.won?'Thắng':'Thua'}</span></header>
    {roster.length>0 ? <div className="history-lineup">{roster.map(({label,name})=><div key={label+name}>
      <ChampionPortrait name={name} image={icons.get(name)}/><strong>{name}</strong><small>{label}</small></div>)}</div>:<p className="micro">Chưa có dữ liệu tướng cho đội này.</p>}
  </section>
}

export default function Explorer() {
  const [league,setLeague] = useState('ALL')
  const [season,setSeason] = useState('')
  const [team,setTeam] = useState('')
  const [page,setPage] = useState(1)
  const [data,setData] = useState<Data | null>(null)
  const [icons,setIcons] = useState<Map<string,string>>(new Map())
  const [error,setError] = useState('')
  const [retry,setRetry] = useState(0)
  const [busy,setBusy] = useState(true)
  useEffect(() => {
    const controller = new AbortController()
    request<Catalog>('/catalog',undefined,controller.signal).then(c => {
      setIcons(new Map(c.champions.flatMap(ch => [[ch.name,ch.image],[ch.label,ch.image]] as [string,string][])))
    }).catch(() => {})
    return () => controller.abort()
  },[])
  useEffect(() => {
    const controller = new AbortController()
    setBusy(true); setError('')
    const qs = new URLSearchParams({league,page:String(page)})
    if(season) qs.set('season',season)
    if(team.trim()) qs.set('team',team.trim())
    request<Data>('/explore?'+qs,undefined,controller.signal)
      .then(d => { if(!controller.signal.aborted) setData(d) })
      .catch(e => { if(!controller.signal.aborted) setError(e.message) })
      .finally(() => { if(!controller.signal.aborted) setBusy(false) })
    return () => controller.abort()
  },[league,season,team,page,retry])
  return <main className="app explorer">
    <header className="explore-header"><h1>Khám phá đấu giải</h1>
      <div className="explore-filters"><label>Giải đấu<select value={league} onChange={e=>{setLeague(e.target.value);setPage(1)}}><option value="ALL">Tất cả giải</option>{data?.leagues.map(l=><option key={l}>{l}</option>)}</select></label>
      <label>Mùa giải<select value={season} onChange={e=>{setSeason(e.target.value);setPage(1)}}><option value="">Tất cả mùa</option>{data?.seasons.map(s=><option key={s}>{s}</option>)}</select></label>
      <label>Tìm đội<input type="search" value={team} onChange={e=>{setTeam(e.target.value);setPage(1)}} placeholder="Tên đội tuyển"/></label></div></header>
    {error ? <p role="alert">{error} <button onClick={()=>setRetry(retry+1)}>Thử lại</button></p> : busy ? <p role="status">Đang tổng hợp dữ liệu…</p> : data && <>
      <div className="explore-stats">{[['Ván đấu',format(data.games)],['Đội tham dự',format(data.teams)],['Patch',data.patches],['Ngày đấu gần nhất',data.through || '-']].map(([label,value])=><div key={label}><small>{label}</small><strong>{value}</strong></div>)}</div>
      <div className="explore-grid"><section className="panel"><h2>Tướng được chọn nhiều nhất</h2>
        {data.leaders.picks.map(([name,n])=><div className="explore-bar" key={name}><ChampionPortrait name={name} image={icons.get(name)} small/><div><strong>{name}</strong><div className="bar-track"><i style={{width:(100*n/data.games)+'%'}}/></div></div><span>{format(n)} ván<small>{(100*n/data.games).toLocaleString('vi-VN',{maximumFractionDigits:1})}%</small></span></div>)}
        {!data.leaders.picks.length && <p>Chưa có quan sát trong bộ lọc này.</p>}</section>
      <section className="panel"><h2>Lịch sử ván đấu</h2>
        {data.matches.map(m=><details className="history-game" key={m.id}><summary>
          <span className="history-meta">{m.league} · {m.date}{m.patch && ' · Patch '+m.patch}</span>
          <strong>{m.sides.blue.team} <em>vs</em> {m.sides.red.team}</strong></summary>
          <div className="history-sides">{(['blue','red'] as const).map(s=><TeamLineup key={s} color={s} side={m.sides[s]} icons={icons}/>)}</div></details>)}
        {!data.games && <p>Chưa có ván ở giải và mùa này.</p>}
        {data.pages>1 && <div className="explore-pager"><button disabled={data.page===1} onClick={()=>setPage(data.page-1)}>Trang trước</button><span>{data.page} / {data.pages}</span><button disabled={data.page===data.pages} onClick={()=>setPage(data.page+1)}>Trang sau</button></div>}
      </section></div></>}
  </main>
}

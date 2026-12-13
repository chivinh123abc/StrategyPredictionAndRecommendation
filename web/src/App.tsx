import { useEffect, useMemo, useRef, useState } from 'react'
import type { DragEvent } from 'react'
import { request } from './api'
import RankWorkspace from './RankWorkspace'
import Explorer from './Explorer'
import Schedule from './Schedule'
import Portal, {pages, type Page} from './Portal'
import SiteNav from './SiteNav'
import ChampionPortrait from './ChampionPortrait'
import type { Candidate, Catalog, Champion, Explanation, GameInput, Role, Session, Settings, Side, SourceComparison, SourceStats, View } from './types'

const ROLES: Role[] = ['top', 'jng', 'mid', 'bot', 'sup']
const ROLE: Record<Role, string> = { top: 'Top', jng: 'Rừng', mid: 'Mid', bot: 'Đường dưới', sup: 'Hỗ trợ' }
const sameNamedTeam = (team: string, other: string) => team !== 'My Team' && team === other
const teamLabel = (team: string) => team === 'My Team' ? 'Đội vô danh' : team
const STORAGE = 'draft-lab-session-v1'
const initial = (): Session => ({ settings: { lookback_days: 60, light_personalization: true, pick_meta: 'common_pick', weighted_seasons: true, prioritize_team: true, plan_next: true, region: 'ALL', blue_team: 'T1', red_team: 'Gen.G', ban_strategy: 'contextual', as_of: null, allow_statistical_auto: false }, completed: [], current: { first_side: 'blue', history: [], swaps: [] } })
function saved(): Session {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE) || 'null')
    if (data?.version === 1 && Array.isArray(data.session?.current?.history) && Array.isArray(data.session?.completed) && typeof data.session?.settings?.blue_team === 'string' && typeof data.session?.settings?.red_team === 'string' && ['blue', 'red'].includes(data.session.current.first_side)) {
      if (data.session.current.history.length === 0 && data.session.completed.length === 0 && data.session.settings.plan_next !== true) {
        return { ...data.session, snapshot_id: null, settings: { ...data.session.settings, plan_next: true } }
      }
      return data.session
    }
  } catch { /* A new draft remains available if browser storage is unavailable. */ }
  return initial()
}
const points = (row: Candidate) => (row.ranking_score ?? row.priority_pct ?? 0).toLocaleString('vi-VN', { maximumFractionDigits: 2 })
function pickOrderPoints(row: Candidate) {
  const score = row.pick_order_score ?? row.continuation?.score
  if (score != null) return (score * 100).toLocaleString('vi-VN', {maximumFractionDigits: 2})
  return row.pair_reservation?.protected_score?.toLocaleString('vi-VN') ?? points(row)
}

const percent = (n: number | null | undefined) => n == null ? '-' : `${(n * 100).toFixed(1)}%`
const signed = (n: unknown) => typeof n !== 'number' ? '-' : `${n > 0 ? '+' : ''}${Math.round(n).toLocaleString('vi-VN')}`
const date = (value: string) => new Date(value).toLocaleDateString('vi-VN')
function localCutoff(value: string | null) {
  if (!value) return ''
  // Earlier sessions stored an inclusive UTC calendar date.
  const instant = new Date(value.length === 10 ? value + 'T23:59:59Z' : value)
  return new Date(instant.getTime() - instant.getTimezoneOffset() * 60000).toISOString().slice(0, 19)
}
function roleSample(row: Candidate) {
  return row.role && `${ROLE[row.role]} · ${row.games ?? 0} trận${row.evidence_status === 'sparse_candidate' ? ' · ít mẫu' : ''}`
}
function banPoints(n:number) {
  return (n*100).toLocaleString('vi-VN',{maximumSignificantDigits:3})
}

function banSummary(row: Candidate, strategy: Settings['ban_strategy']) {
  if (strategy === 'legacy') return 'Ưu tiên lịch sử (Legacy)'
  const v=row.ban_value_breakdown
  if (!v) return 'Thiếu dữ liệu phân tích ban'
  const effects=[]
  if(v.enemy_base_loss>0)effects.push('Ép địch +'+banPoints(v.enemy_base_loss))
  if(v.enemy_pair_loss>0)effects.push('Phá cặp +'+banPoints(v.enemy_pair_loss))
  if(v.team_bonus)effects.push('Đội hay cấm +'+banPoints(v.team_bonus))
  const cost=v.own_base_cost+v.own_pair_cost
  if(cost>0)effects.push('Tự hại -'+banPoints(cost))
  return effects.join(' · ')||'Chưa thấy lợi ích cấm ở lượt này'
}

function laneSummary(row: Candidate) {
  const lane = row.lane_review
  if (!lane?.opponent) return null
  if (!lane.games) return `vs ${lane.opponent}: chưa có mẫu`
  const pro = row.matchup_source_comparison?.find(p => p.role === row.role && p.opponent === lane.opponent)?.pro
  const gold = pro?.gold_diff_15_n ? ` · GD15 ${signed(pro.gold_diff_15_mean)}` : ''
  return `vs ${lane.opponent}: ${lane.wins ?? 0}/${lane.games}T${gold}`
}
function list(value: string | undefined): string { try { return JSON.parse(value || '[]').join(', ') || 'Chưa có mẫu' } catch { return 'Chưa rõ' } }

function Portrait({ name, lookup, small = false }: { name?: string; lookup: Map<string, Champion>; small?: boolean }) {
  const champion = name ? lookup.get(name) : undefined
  return <ChampionPortrait name={champion?.label} image={champion?.image} small={small} />
}

function StatusGlyph({ kind, title }: { kind: 'lock' | 'warn' | 'sparse' | 'missing'; title?: string }) {
  return <i className={`status-glyph ${kind}`} title={title} aria-label={title}>
    {kind === 'lock' && <svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><path d="M6 1.2l1.45 2.95 3.25.47-2.35 2.29.56 3.24L6 8.62 3.09 10.15l.56-3.24L1.3 4.62l3.25-.47L6 1.2z" fill="currentColor" /></svg>}
    {kind === 'warn' && <svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><rect x="5.2" y="1.8" width="1.6" height="5.4" rx="0.8" fill="currentColor" /><circle cx="6" cy="9.4" r="1" fill="currentColor" /></svg>}
    {kind === 'sparse' && <svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><path d="M1.8 6.4c1.1-1.6 2.5-1.6 4.2 0s3.1 1.6 4.2 0" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" /></svg>}
    {kind === 'missing' && <svg width="10" height="10" viewBox="0 0 12 12" aria-hidden="true"><circle cx="6" cy="6" r="4.1" fill="none" stroke="currentColor" strokeWidth="1.4" /><line x1="3.1" y1="8.9" x2="8.9" y2="3.1" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg>}
  </i>
}

function SourceTable({ row }: { row: SourceComparison }) {
  const labels: Record<string, string> = { opposite_supported_intervals: 'Hai nguồn cho khoảng lợi thế trái chiều.', opposite_means_uncertain: 'Trung bình trái chiều, nhưng còn bất định.', insufficient_measurements: 'Chưa đủ số đo để so sánh lợi thế.', no_observed_direction_conflict: 'Chưa thấy trung bình trái chiều.' }
  const metrics = [['gold_diff_10', 'Chênh vàng · 10′'], ['gold_diff_15', 'Chênh vàng · 15′'], ['xp_diff_10', 'Chênh XP · 10′'], ['xp_diff_15', 'Chênh XP · 15′'], ['cs_diff_10', 'Chênh CS · 10′'], ['cs_diff_15', 'Chênh CS · 15′']]
  function uncertainty(source: SourceStats, key: string) { return `${signed(source[`${key}_mean_ci95_low`])} … ${signed(source[`${key}_mean_ci95_high`])}` }
  return <section className="source-block" data-testid="source-comparison">
    <div className="section-line"><strong>Gặp {row.opponent}</strong><span>p(vị trí) {row.enemy_role_probability.toFixed(2)}</span></div>
    <table className="source-table"><thead><tr><th>Chỉ số</th><th>Pro</th><th>Rank</th></tr></thead><tbody>
      <tr><td>Số trận</td><td>{row.pro.games}</td><td>{row.rank.games}</td></tr>
      <tr><td>Thắng cả trận</td>{[row.pro, row.rank].map((source, i) => <td key={i}>{percent(source.winrate)}<small>CI95 {percent(source.ci95_wilson[0])}–{percent(source.ci95_wilson[1])}</small></td>)}</tr>
      {metrics.map(([key, label]) => <tr key={key}><td>{label}</td>{[row.pro, row.rank].map((source, i) => <td key={i}>{signed(source[`${key}_mean`])}<small>n={String(source[`${key}_n`] ?? 0)} · CI {uncertainty(source, key)}</small></td>)}</tr>)}
    </tbody></table>
    <p className="evidence-note">{labels[row.comparison.gd15_comparison] || 'Hai nguồn chưa đủ bằng chứng.'} {row.comparison.sample_status === 'insufficient_samples' && 'Có nguồn dưới 5 mẫu.'}</p>
    <details><summary>Nguồn và thời điểm</summary><p>Pro: {list(row.pro.platforms)} · patch {list(row.pro.patches)}</p><p>Rank: {list(row.rank.platforms)} · patch {list(row.rank.patches)}</p><p>Rank được chụp cho phiên lúc {new Date(row.rank_frozen_at).toLocaleString('vi-VN')}. Đây là rank tại lúc kiểm tra, không xác nhận rank lịch sử chính xác.</p></details>
  </section>
}

function Inspector({ advice, title, notice, onClose }: { advice: Candidate | null; title: string; notice?: string | null; onClose: () => void }) {
  const [collapsed, setCollapsed] = useState(false)
  return <aside className="panel inspector" aria-label="Bằng chứng gợi ý">
    <div className="panel-heading"><button className="quiet inspector-collapse" aria-expanded={!collapsed} aria-controls="inspector-body" onClick={() => setCollapsed(value => !value)}><span className="eyebrow">HIỂU LỰA CHỌN</span><span>{collapsed ? `▸ Mở rộng · ${title}` : '▾ Thu gọn toàn bộ'}</span></button><button className="quiet" onClick={onClose} aria-label="Đóng hiểu lựa chọn">Đóng ×</button></div>
    {!collapsed && <div id="inspector-body">
    <h2>{title}</h2>
    {!advice ? <p className="empty-copy">{notice || 'Chọn một gợi ý để xem lý do và số mẫu. Bạn cũng có thể bấm vào một lượt trong lịch sử.'}</p> : <>
      {advice.ban_evidence?.requires_review && <div className="warning" data-testid="ban-evidence-review"><strong>Hạ ưu tiên ban: thiếu mẫu ngoài cặp</strong><p>{advice.ban_evidence.reason}</p><p>Điểm nền không chứng minh giá trị độc lập khi đối tác chính đã mất. Chỉ chọn tay nếu có lý do bổ sung; chế độ test pick không bỏ qua kiểm tra ban này.</p></div>}
      {advice.review_required && !advice.ban_evidence && <div className="warning">Thiếu bằng chứng đối đầu đủ mẫu. Lựa chọn này chưa được xác nhận là counter.</div>}
      {advice.ban_history && <details data-testid="ban-history"><summary>Lịch sử ban · patch {advice.ban_history.patch || 'chưa có'}</summary><p>{advice.ban_history.ban_games}/{advice.ban_history.games} trận bị ban · Pha đầu: {advice.ban_history.phase1_ban_games} · Pha sau: {advice.ban_history.phase2_ban_games}</p><p>Đếm theo trận trong đúng phạm vi dữ liệu đang xem. Chưa cộng vào điểm ban; tần suất không phải bằng chứng ban tối ưu.</p></details>}
      {advice.lane_review?.requires_review && <div className="warning" data-testid="lane-review"><strong>Kèo cùng đường chưa đủ căn cứ</strong><p>{advice.lane_review.reason}</p><p>Chỉ xác nhận tay hoặc bật chế độ test mới chấp nhận lựa chọn này.</p></div>}
      {advice.lane_review?.opponent && <p className="micro">Cận dưới CI95 của WR cả trận: {percent(advice.lane_review.ranking_confidence_bound)} (tham khảo). Số mẫu đối đầu chỉ phân hạng khi điểm tổng bằng nhau.</p>}
      {advice.pair_reservation?.reason && <div className={advice.pair_reservation.status === 'secure_now' ? 'pair-safe-note' : 'warning'}><strong>{advice.pair_reservation.status === 'secure_now' ? 'Ưu tiên giữ cặp bot' : 'Kiểm tra cặp bot'}</strong><p>{advice.pair_reservation.reason}</p>{advice.pair_reservation.role_games == null && advice.pair_reservation.supported_partners && <p>Đối tác đủ mẫu: {advice.pair_reservation.supported_partners.map(p => `${p.champion} (n=${p.games})`).join(', ') || 'Chưa có'}</p>}{advice.pair_reservation.pair_evidence && <p>n={advice.pair_reservation.pair_evidence.games} · WR cả trận {percent(advice.pair_reservation.pair_evidence.winrate)} · CI95 {advice.pair_reservation.pair_evidence.ci95_wilson.map(percent).join('–')}</p>}</div>}
      {!!advice.season_partners?.length && <section className="evidence-note"><strong>Phối hợp với đội mình</strong>
        {advice.season_partners.map(p => <p key={p.ally_role}>{p.ally} · {p.games} ván cùng đội trong mẫu gần đây · {p.season_pair_games}/{p.season_anchor_games} ván ghép trong lịch sử trước đó của đồng đội (cùng mùa, mọi giải)</p>)}
      </section>}
      {advice.base_priority != null && advice.composition_lift != null && advice.score_components?.composition && <p className="evidence-note">Điểm nền <strong>{(100 * advice.base_priority).toLocaleString('vi-VN', {maximumFractionDigits: 2})}</strong> · Sau khi xét đội hình <strong>{points(advice)}</strong></p>}
      {advice.historical && <div className="fact-grid"><div><span>Lịch sử tướng / role</span><strong>{advice.historical.games}<small> trận</small></strong></div><div><span>Thắng cả trận</span><strong>{percent(advice.historical.winrate)}</strong></div></div>}
      {advice.pair_reservation?.role_games != null && <section className="evidence-note">
        <strong>Đối tác đường dưới trong {advice.pair_reservation.role_games} ván</strong>
        <p>Còn chọn được · {advice.pair_reservation.supported_partners?.map(p => `${p.champion} (${p.games} ván)`).join(', ') || 'Chưa có cặp đủ mẫu'}</p>
        {advice.pair_reservation.enemy_bans_before_next_own_pick > 0 && <p>Nếu đối thủ dồn {advice.pair_reservation.enemy_bans_before_next_own_pick} lượt cấm vào các đối tác này, còn ít nhất {advice.pair_reservation.worst_case_partners_remaining} lựa chọn sau các lượt cấm.</p>}
        {advice.pair_reservation.ban_window && <p>Khi áp lại các cặp ban 4–5 từng xuất hiện ở cùng bên chọn trước/sau, còn ít nhất một đối tác trong {advice.pair_reservation.ban_window.windows-advice.pair_reservation.ban_window.wiped}/{advice.pair_reservation.ban_window.windows} trường hợp.</p>}
        {!!advice.pair_reservation.blocked_partners?.length && <p>{advice.pair_reservation.blocked_partners.map(p => `${p.champion} (${p.games} ván, ${p.reason === 'unavailable' ? 'đã bị khóa' : 'ngoài danh sách ứng viên'})`).join(', ')}</p>}
      </section>}
      <div className="reason-list">{(advice.reasons || (advice.reason ? [advice.reason] : [])).slice(0, 3).map((reason, i) => <p key={i}>{reason}</p>)}</div>
      {advice.ban_value_breakdown && <details data-testid="ban-value-breakdown"><summary>Điểm ban: nền, cặp và chi phí tự cấm</summary><p>Lợi ích nền: {(advice.ban_value_breakdown.enemy_base_loss * 100).toFixed(3)} · Lợi ích phá cặp còn mở: {(advice.ban_value_breakdown.enemy_pair_loss * 100).toFixed(3)}</p><p>Chi phí tự cấm nền: {(advice.ban_value_breakdown.own_base_cost * 100).toFixed(3)} · Chi phí mất cặp của mình: {(advice.ban_value_breakdown.own_pair_cost * 100).toFixed(3)}</p>{advice.ban_value_breakdown.team_bonus != null && <p>Thói quen của đội ở lượt này trước các đối thủ khác · {advice.ban_value_breakdown.team_slot_bans}/{advice.ban_value_breakdown.team_slot_games} ván · +{banPoints(advice.ban_value_breakdown.team_bonus)} điểm</p>}<p>Ưu tiên ban ròng: {(advice.ban_value_breakdown.net_priority * 100).toFixed(3)} = lợi ích nền + phá cặp − hai chi phí{advice.ban_value_breakdown.team_bonus != null && ' + thói quen cấm của đội'}. Giá trị cặp tính một lần cho cả đội; cặp đã mất không được tính lại. Đây là điểm heuristic, không phải xác suất thắng.</p></details>}
      {!!advice.ban_partner_availability?.length && <details data-testid="ban-partner-availability"><summary>Đối tác còn khả dụng khi xét ban</summary>{advice.ban_partner_availability.map(p => <div key={`${p.side}:${p.role}`}><p>{p.side === 'enemy' ? 'Đối thủ' : 'Đội mình'} · {ROLE[p.role]} · Điểm nền giữ nguyên: {p.base_score.toFixed(3)} · {p.available_partner_count} đối tác còn khả dụng</p><p>{p.historical_partners.map(a => `${a.champion} (n=${a.games}, ${a.available ? 'còn khả dụng' : a.blocked_reason === 'out_of_pool' ? 'ngoài pool hiện tại' : 'đã cấm/chọn/khóa'})`).join(' · ')}</p></div>)}<p>Phần cặp được tính riêng ở cấp đội, dựa trên association lịch sử đủ mẫu; chưa chứng minh phối hợp cơ chế hay tăng thắng. Cặp đã bị phá không làm giảm điểm nền của tướng.</p></details>}
      {advice.score_components && <details><summary>Thành phần điểm</summary><div className="components">{Object.entries(advice.score_components).map(([key, part]) => <div key={key}><span>{key === 'pick_frequency' ? 'Tần suất chọn theo vị trí' : key === 'composition' ? 'Tần suất phối hợp đội mình' : key === 'matchup' ? 'Đối đầu đội địch' : key === 'content' ? 'Tương đồng & Lọc cộng tác (CB+CF)' : key}</span>{key === 'composition' && advice.composition_lift != null ? <b>{advice.composition_lift.toFixed(3)} <small>mũ {part.weight}</small></b> : <b>{part.value.toFixed(3)} <small>× {part.weight}</small></b>}</div>)}</div><p>Điểm ưu tiên, không phải xác suất thắng. Vàng/XP/CS đầu trận hiện dùng để giải thích, chưa cộng vào điểm gốc. Kèo đã lộ được kiểm tra số mẫu riêng. Nhóm cùng mức bằng chứng xếp theo điểm gốc; Wilson của kèo ít mẫu chỉ để tham khảo.</p></details>}
      {(advice.matchup_source_comparison || []).map(row => <SourceTable key={`${row.role}:${row.opponent}`} row={row} />)}
      {!advice.matchup_source_comparison?.length && <p className="empty-copy">{advice.historical ? 'Chưa có đối thủ cùng vị trí được hỗ trợ để hiển thị bảng Pro / Rank.' : 'Gợi ý ban dựa trên lịch sử và pool lựa chọn. Không có tỷ lệ thắng được gán cho lượt ban.'}</p>}
    </>}
    <p className="inspector-foot">Số liệu lịch sử chỉ để tham khảo, không chứng minh khắc chế cơ học hay đảm bảo thắng. "-" nghĩa là thiếu dữ liệu.</p>
    </div>}
  </aside>
}

export default function App() {
  const readMode = () => location.hash.slice(1)
  const [mode, setMode] = useState(readMode)
  const [slug,rawEntity] = mode.split('/')
  const page:Page = Object.hasOwn(pages,slug) ? slug as Page : 'home'
  let entity = ''
  try { entity = decodeURIComponent(rawEntity || '') } catch { entity = rawEntity }
  useEffect(() => {
    const update = () => { setMode(readMode()); window.scrollTo(0,0) }
    window.addEventListener('hashchange',update)
    return () => window.removeEventListener('hashchange',update)
  },[])
  useEffect(()=>{document.title=pages[page]+' · Draft Lab'},[page])
  return <>
    <a className="skip-content" href="#page-content" onClick={event => {
      event.preventDefault()
      document.getElementById('page-content')?.focus()
    }}>Đi tới nội dung chính</a>
    <SiteNav page={page}/>
    <div id="page-content" tabIndex={-1}>
    {page === 'schedule' ? <Schedule/> : page === 'pro' ? <ProWorkspace /> : page === 'rank' ? <RankWorkspace /> : page === 'explore' ? <Explorer /> : <Portal page={page} entity={entity}/>}
    </div>
  </>
}

function ProWorkspace() {
  const [session, setSession] = useState<Session>(saved)
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [view, setView] = useState<View | null>(null)
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const [retry, setRetry] = useState(0)
  const [selected, setSelected] = useState<Candidate | null>(null)
  const [inspection, setInspection] = useState<Explanation | null>(null)
  const [inspectorOpen, setInspectorOpen] = useState(false)
  const [onlyRole, setOnlyRole] = useState<Role | null>(null)
  const [planEnabled, setPlanEnabled] = useState(true)
  const planSide: Side | null = planEnabled ? (session.settings.plan_side || 'blue') : null
  const goals=session.settings.pick_goals || []
  const goalDialog = useRef<HTMLDialogElement>(null)
  const [goalRole,setGoalRole] = useState<Role | null>(null)
  const [goalSearch,setGoalSearch] = useState('')
  const goalOptions = (catalog?.champions || []).filter(c => !goals.some(g => g.champion === c.name) && c.label.toLocaleLowerCase().includes(goalSearch.trim().toLocaleLowerCase()))
  const [manual, setManual] = useState(false)
  const [search, setSearch] = useState('')
  const [manualName, setManualName] = useState('')
  const [manualRoleOverride, setManualRoleOverride] = useState<Role | null>(null)
  const [dragging, setDragging] = useState<{side: Side; champion: string} | null>(null)
  const [displayIndex, setDisplayIndex] = useState(session.completed.length)
  const [automating, setAutomating] = useState(false)
  const [autoSide, setAutoSide] = useState<Side | null>(null)
  const [nextFirstSide, setNextFirstSide] = useState<Side | ''>('')
  const autoRef = useRef(false)
  const autoSideRef = useRef<Side | null>(null)
  autoSideRef.current = autoSide
  const generation = useRef(0)
  useEffect(() => () => { autoRef.current = false }, [])
  const lookup = useMemo(() => new Map(catalog?.champions.map(champion => [champion.name, champion]) || []), [catalog])
  const label = (name: string) => lookup.get(name)?.label || name
  const activeIndex = session.completed.length
  const archive = displayIndex !== activeIndex
  const game = view?.games[displayIndex]
  const turn = archive ? null : view?.turn
  const bothAnonymous = session.settings.blue_team === 'My Team' && session.settings.red_team === 'My Team'
  const names = bothAnonymous ? { blue: 'Đội vô danh xanh', red: 'Đội vô danh đỏ' } : { blue: teamLabel(session.settings.blue_team), red: teamLabel(session.settings.red_team) }
  const teams = catalog?.regions.find(r => r.code === session.settings.region)?.teams || []
  const lockedSettings = session.current.history.length > 0 || session.completed.length > 0
  const unavailable = new Set(game ? [...game.used_champions, ...game.bans.blue, ...game.bans.red, ...Object.values(game.picks.blue), ...Object.values(game.picks.red)] : [])
  const manualPlacement = view?.role_preferences?.[manualName]?.find(p => turn && !game?.picks[turn.side][p.role])
  const manualRole = manualRoleOverride ?? manualPlacement?.role
  const chosenRoleGames = view?.role_preferences?.[manualName]?.find(p => p.role === manualRoleOverride)?.games || 0

  function accept(next: View) {
    setView(next); setSession(next.session); setOnlyRole(next.only_role); setDisplayIndex(next.session.completed.length)
    setSelected(null); setInspection(null); setInspectorOpen(false); setManual(false); setManualName(''); setSearch(''); setDragging(null); setError('')
    setNextFirstSide(''); setManualRoleOverride(null)
    try { localStorage.setItem(STORAGE, JSON.stringify({ version: 1, session: next.session })) } catch { /* Export remains available. */ }
  }

  useEffect(() => {
    const controller = new AbortController(); const id = ++generation.current
    setBusy(true)
    Promise.all([request<Catalog>('/catalog', undefined, controller.signal).then(data => { if (id === generation.current) setCatalog(data); return data }), request<View>('/draft/view', { session }, controller.signal)])
      .then(([data, draft]) => { if (id === generation.current) { setCatalog(data); accept(draft) } })
      .catch(reason => { if (!controller.signal.aborted) setError(reason instanceof TypeError ? 'Chưa kết nối được phần xử lý. Kiểm tra cửa sổ chạy ứng dụng rồi thử lại.' : reason.message) })
      .finally(() => { if (id === generation.current) setBusy(false) })
    return () => controller.abort()
    // Session changes are submitted explicitly, so a move is never sent twice by an effect.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [retry])

  async function submit(path: string, next = session, extra: Record<string, unknown> = {}, role = onlyRole) {
    const id = ++generation.current; setBusy(true); setError('')
    try { const result = await request<View>(path, { session: next, only_role: role, ...extra }); if (id === generation.current) accept(result) }
    catch (reason) { if (id === generation.current) { setSession(view?.session || session); setError(reason instanceof Error ? reason.message : 'Không thể thực hiện thao tác.') } }
    finally { if (id === generation.current) setBusy(false) }
  }

  function setting<K extends keyof Settings>(key: K, value: Settings[K]) {
    const next = { ...session, settings: { ...session.settings, [key]: value } }
    if (key !== 'allow_statistical_auto') next.snapshot_id = null
    if (key === 'region') {
      const available = catalog?.regions.find(r => r.code === value)?.teams || []
      if (!available.includes(next.settings.blue_team)) next.settings.blue_team = available.find(t => !sameNamedTeam(t, next.settings.red_team)) || available[0]
      if (!available.includes(next.settings.red_team) || sameNamedTeam(next.settings.red_team, next.settings.blue_team)) next.settings.red_team = available.find(t => !sameNamedTeam(t, next.settings.blue_team)) || available[0]
    }
    if (key === 'allow_statistical_auto') setSession(next)
    void submit('/draft/view', next)
  }

  async function autoGame() {
    autoRef.current = true; setAutomating(true); setBusy(true); setError(''); let next = session
    try {
      for (let i = 0; i < 20 && autoRef.current; i++) {
        const result = await request<View>('/draft/action', { session: next, only_role: null, auto: true })
        accept(result); next = result.session
        if (!result.turn) break
        await new Promise(resolve => setTimeout(resolve, 90))
      }
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Tự draft đã dừng.') }
    finally { autoRef.current = false; setAutomating(false); setBusy(false) }
  }

  async function runAutoSide(targetSide: Side, startView: View) {
    autoRef.current = true; setAutomating(true); setBusy(true); setError('')
    let current = startView
    try {
      for (let i = 0; i < 20 && autoRef.current && autoSideRef.current === targetSide; i++) {
        if (!current.turn || current.turn.side !== targetSide) break
        const top = current.recommendations[0]
        if (!top) {
          setError(`Không còn gợi ý tự động cho bên ${targetSide === 'blue' ? 'Xanh' : 'Đỏ'}.`)
          setAutoSide(null)
          break
        }
        await new Promise(resolve => setTimeout(resolve, 220))
        if (!autoRef.current || autoSideRef.current !== targetSide) break
        const result = await request<View>('/draft/action', {
          session: current.session,
          only_role: null,
          champion: top.champion,
          role: current.turn.action === 'pick' ? top.role : null,
        })
        accept(result)
        current = result
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Tự chọn một bên đã dừng.')
      setAutoSide(null)
    } finally {
      autoRef.current = false; setAutomating(false); setBusy(false)
    }
  }

  useEffect(() => {
    if (!autoSide || busy || automating || archive || !view?.turn) return
    if (view.turn.side !== autoSide) return
    void runAutoSide(autoSide, view)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoSide, view, busy, automating, archive])

  function toggleAutoSide(side: Side) {
    setAutoSide(prev => (prev === side ? null : side))
  }

  async function inspectTurn(index: number) {
    if (inspection?.move.turn === index && inspectorOpen) { setInspection(null); setInspectorOpen(false); return }
    setBusy(true); setError('')
    try { setInspection(await request<Explanation>('/draft/explain', { session, game_index: displayIndex, turn: index })); setInspectorOpen(true) }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Không đọc được bằng chứng.') }
    finally { setBusy(false) }
  }

  function undo() {
    const history = session.current.history.slice(0, -1)
    if (autoSide) setAutoSide(null)
    void submit('/draft/view', { ...session, current: { ...session.current, history, swaps: session.current.swaps.filter(s => s.after_turn <= history.length) } })
  }

  function nextGame() {
    if (!nextFirstSide) return
    const next: GameInput = { first_side: nextFirstSide, history: [], swaps: [] }
    void submit('/draft/view', { ...session, completed: [...session.completed, session.current], current: next }, {}, null)
  }

  function dropChampion(event: DragEvent<HTMLDivElement>, side: Side, target_role: Role) {
    event.preventDefault()
    if (busy || archive) return
    try {
      const source = JSON.parse(event.dataTransfer.getData('application/x-draft-slot')) as {side: Side; champion: string}
      setDragging(null)
      if (source.side !== side) { setError('Chỉ đổi vị trí tướng trong cùng một đội.'); return }
      if (game?.picks[side][target_role] === source.champion) return
      void submit('/draft/swap', session, {side, champion: source.champion, target_role})
    } catch { setDragging(null) }
  }

  function download() {
    const file = new Blob([JSON.stringify({ version: 1, session, scope: view?.scope, explanation_sources: view?.explanation_sources, configuration: view?.configuration, boards: view?.games, interpretation: 'Draft demo; no game results or causal win uplift.' }, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(file); const anchor = document.createElement('a'); anchor.href = url; anchor.download = 'draft-lab-bo5.json'; anchor.click(); URL.revokeObjectURL(url)
  }

  return <div className="app">
    <header className="topbar">
      <div className="header-note">Đấu giải <span className="dot">·</span> Bản chụp lịch sử</div>
      <div className="header-actions"><button className="quiet" onClick={download}>↓ Xuất JSON</button><button className="outline" onClick={() => { setManual(false); setAutoSide(null); void submit('/draft/view', initial(), {}, null) }} disabled={busy}>↻ Phiên mới</button></div>
    </header>

    <div className="page-title"><h1>Pro Draft <small>· Fearless BO5</small></h1>{view && <div className="data-stamp"><span className="status-dot" />{view.scope.region} <b>PATCH {view.scope.dataset_patch}</b><small>Dữ liệu đến {date(view.scope.data_through)} · {view.scope.history_games} trận trong cửa sổ{view.scope.requested_as_of.slice(0,4) > view.scope.data_through.slice(0,4) && ` · Chưa có dữ liệu mùa ${view.scope.requested_as_of.slice(0,4)} trong phạm vi này`}</small></div>}</div>
    {view && <div className="configuration-strip" data-testid="configuration">
      <span>Cấm · <b>{session.settings.ban_strategy === 'series' ? 'Theo series ở 6 lượt đầu (phiên đã lưu)' : session.settings.ban_strategy === 'legacy' ? 'Lịch sử (phiên cũ)' : 'Theo ngữ cảnh (Contextual)'}</b></span>
      <span title={view.configuration.snapshot_id}>Phiên dữ liệu <code>{view.configuration.snapshot_id.slice(0, 12)}</code></span>
    </div>}
    {error && <div className="error-banner" role="alert"><span>{error}</span>{!view && <button onClick={() => setRetry(n => n + 1)} disabled={busy}>Thử lại</button>}</div>}

    <div className="workspace">
      <aside className="setup panel">
        <div className="setup-header"><div><h2>Thiết lập ván đấu</h2></div>
          <div className="series-navigation"><span className="micro">FEARLESS BO5 · Ván {activeIndex + 1}</span><div className="game-tabs" aria-label="Các ván draft">{Array.from({ length: 5 }, (_, index) => <button key={index} className={displayIndex === index ? 'active' : ''} disabled={index > activeIndex || busy} onClick={() => { setDisplayIndex(index); setInspection(null); setInspectorOpen(false); setSelected(null); setManualName('') }}>{index + 1}{view?.games[index]?.complete && <small>✓</small>}</button>)}</div></div>
          {view && !view.turn && !view.series_complete && <div className="next-game-choice"><label>Chọn trước ván {activeIndex + 2}<select aria-label="Đội chọn trước ván tiếp theo" value={nextFirstSide} disabled={busy} onChange={e => setNextFirstSide(e.target.value as Side | '')}><option value="">Chọn đội…</option><option value="blue">{names.blue} · Blue</option><option value="red">{names.red} · Red</option></select></label><button className="primary" onClick={nextGame} disabled={busy || !nextFirstSide}>Sang ván {activeIndex + 2} →</button></div>}
        </div>
        <div className="setup-fields">
        <label>Giải / khu vực<select value={session.settings.region} disabled={busy || lockedSettings} onChange={e => setting('region', e.target.value as Settings['region'])}>{(catalog?.regions || [{ code: 'WLDS', teams: [], games: 0 }]).map(r => <option key={r.code} value={r.code}>{r.code === 'WLDS' ? 'Worlds · WLDS' : r.code}</option>)}</select></label>
        <label>Đội xanh<select aria-label="Đội xanh" value={session.settings.blue_team} disabled={busy || lockedSettings} onChange={e => setting('blue_team', e.target.value)}>{teams.map(t => <option key={t} value={t} disabled={sameNamedTeam(t, session.settings.red_team)}>{t === 'My Team' ? teamLabel(t) + ' · Không có dữ liệu riêng' : t}</option>)}</select></label>
        <label>Đội đỏ<select aria-label="Đội đỏ" value={session.settings.red_team} disabled={busy || lockedSettings} onChange={e => setting('red_team', e.target.value)}>{teams.map(t => <option key={t} value={t} disabled={sameNamedTeam(t, session.settings.blue_team)}>{t === 'My Team' ? teamLabel(t) + ' · Không có dữ liệu riêng' : t}</option>)}</select></label>
        <label>Đội chọn trước<select aria-label="Đội chọn trước" value={session.current.first_side} disabled={busy || session.current.history.length > 0} onChange={e => void submit('/draft/view', { ...session, current: { ...session.current, first_side: e.target.value as Side } })}><option value="blue">{names.blue} · Xanh</option><option value="red">{names.red} · Đỏ</option></select></label>
        <label>Mốc dữ liệu (giờ địa phương)<input type="datetime-local" step="1" value={localCutoff(session.settings.as_of)} disabled={busy || lockedSettings} onChange={e => setting('as_of', e.target.value ? new Date(e.target.value).toISOString() : null)} /></label>
        <label>Cửa sổ lịch sử<select aria-label="Cửa sổ lịch sử" value={session.settings.lookback_days || 60} disabled={busy || lockedSettings} onChange={e => setting('lookback_days', Number(e.target.value) as 60 | 120 | 180)}><option value={60}>60 ngày · Sát patch</option><option value={120}>120 ngày · Qua kỳ nghỉ</option><option value={180}>180 ngày · Nửa mùa giải</option></select></label>
        </div>
        <div className="setup-footer">
        <p className="muted">{game?.used_champions.length || 0} tướng bị khóa từ các ván trước. Ban thường được đặt lại mỗi ván.</p>
        <label className="checkbox"><input type="checkbox" checked={!!session.settings.prioritize_team} disabled={busy || lockedSettings} onChange={e => setting('prioritize_team', e.target.checked)} /><span>Ưu tiên phối hợp đội mình <small>(trọng số cặp đường dưới +25%)</small></span></label>
        {session.settings.ban_strategy !== 'legacy' && <label className="checkbox"><input type="checkbox" checked={!!session.settings.protect_options} disabled={busy || lockedSettings} onChange={e => setting('protect_options', e.target.checked)} /><span>Giữ phương án qua pha cấm</span></label>}
        <label className="checkbox"><input type="checkbox" checked={session.settings.allow_statistical_auto} disabled={busy} onChange={e => setting('allow_statistical_auto', e.target.checked)} /><span>Cho phép chọn thiếu bằng chứng <small>(chỉ test)</small></span></label>
        </div>
      </aside>

      <main className="draft-main">
        <section className="turn-bar" aria-live="polite" data-testid="current-turn">
          <div className="turn-bar-left"><span className="eyebrow">{archive ? `ĐANG XEM VÁN ${displayIndex + 1}` : `VÁN ${activeIndex + 1} / 5`}</span><h2>{archive ? 'Lịch sử draft' : turn ? <><span className={`side-dot ${turn.side}`} />{names[turn.side]} <span className="turn-kind">{turn.action === 'ban' ? 'cấm' : 'chọn'} {turn.number}</span></> : view ? 'Đã hoàn tất draft' : 'Đang nạp lịch sử…'}</h2></div>
          {view?.games.some(g => g.complete) && (
            <div className="turn-fearless" role="group" aria-label="Lịch sử tướng đã chốt Fearless BO5">
              {view.games.map((game, index) => game.complete && (
                <div key={index} className="tf-game done">
                  <span className="tf-label">V{index + 1}</span>
                  <div className="tf-grid">
                    {(['blue', 'red'] as const).map(side => (
                      <div className={`tf-side ${side}`} key={side}>
                        {ROLES.map(role => {
                          const champion = game.picks[side][role]
                          if (!champion) return null
                          const title = `Ván ${index + 1} · ${names[side]} (${ROLE[role]}): ${label(champion)}`
                          return <span key={role} className={`tf-thumb ${side}`} title={title} role="img" aria-label={title}>
                            <Portrait name={champion} lookup={lookup} small />
                          </span>
                        })}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
          <div className="turn-bar-right"><button className="outline turn-undo" disabled={busy || archive || !session.current.history.length} onClick={undo}>← Hoàn tác ban/pick</button><div className="turn-counter">{game?.history.length || 0}<span>/20 lượt</span></div></div>
        </section>
        <div className="teams-grid">{(['blue', 'red'] as Side[]).map(side => <section key={side} className={`team-panel ${side} ${turn?.side === side ? 'acting' : ''}`} aria-label={`Bảng đội ${side === 'blue' ? 'xanh' : 'đỏ'}`}>
          <div className="team-heading">
            <div className="team-identity"><span>{side === 'blue' ? 'BLUE SIDE' : 'RED SIDE'}</span><strong>{names[side]}</strong></div>
            <label className={`team-plan-toggle ${planSide === side ? 'active' : ''}`}>
              <input
                type="checkbox"
                checked={planSide === side}
                disabled={busy || (lockedSettings && goals.length > 0)}
                onChange={() => {
                  if (planSide === side) {
                    setPlanEnabled(false)
                    if (goals.length > 0 && !lockedSettings) setting('pick_goals', [])
                  } else {
                    setPlanEnabled(true)
                    if (session.settings.plan_side !== side) {
                      if (!lockedSettings) {
                        setting('plan_side', side)
                      } else {
                        setSession(prev => ({ ...prev, settings: { ...prev.settings, plan_side: side } }))
                      }
                    }
                  }
                }}
              />
              <span>Lập kế hoạch</span>
              {planSide === side && <b>{goals.length}/5</b>}
            </label>
            {turn?.side === side && <span className="turn-chip">Đến lượt</span>}
          </div>
          {!archive && planSide === side && !!view?.missing_plan_roles?.length && <div className="board-plan-warning">Thiếu mục tiêu ở {view.missing_plan_roles.map(r => ROLE[r]).join(', ')} · Các tướng còn mở được xét theo bàn draft.</div>}
          <div className="ban-slots">{Array.from({ length: 5 }, (_, index) => { const champion = game?.bans[side][index]; return <div key={index} className={`ban-slot ${index === 3 ? 'phase-two' : ''} ${turn?.action === 'ban' && turn.side === side && turn.number === index + 1 ? 'next' : ''}`} title={champion ? label(champion) : `Ban ${index + 1}`}><Portrait name={champion} lookup={lookup} small /><span>B{index + 1}</span></div> })}</div>
          <div className="role-slots">{ROLES.map(role => { const champion = game?.picks[side][role]; return <div data-testid={`slot-${side}-${role}`} className={`role-slot ${champion ? 'filled' : ''} ${dragging?.side === side ? 'drop-zone' : ''}`} key={role} draggable={!!champion && !busy && !archive} onDragStart={event => { if (!champion) return; setDragging({side,champion}); event.dataTransfer.setData('application/x-draft-slot', JSON.stringify({side,champion})); event.dataTransfer.effectAllowed='move' }} onDragEnd={() => setDragging(null)} onDragOver={event => { if (!busy && !archive) { event.preventDefault(); event.dataTransfer.dropEffect='move' } }} onDrop={event => dropChampion(event,side,role)}><span className="role-glyph" title={ROLE[role]}>{role === 'jng' ? 'J' : role.slice(0, 1).toUpperCase()}</span><Portrait name={champion} lookup={lookup} /><div className="slot-copy"><span>{ROLE[role]}</span><strong>{champion ? label(champion) : 'Chưa chọn'}</strong><small>{view?.rosters[side]?.[role] || (session.settings[side === 'blue' ? 'blue_team' : 'red_team'] === 'My Team' ? 'Không có hồ sơ tuyển thủ' : 'Chưa có hồ sơ tuyển thủ')}</small></div>{champion && <select className="swap-select" aria-label={`Đổi vị trí ${label(champion)}`} value={role} disabled={busy || archive} onChange={e => void submit('/draft/swap', session, { side, champion, target_role: e.target.value })}>{ROLES.map(r => <option key={r} value={r}>{ROLE[r]}</option>)}</select>}
            {side === planSide && <div className="board-role-goals">
              {goals.filter(g => g.role === role).map(g => {
                const status = champion === g.champion ? 'Đã chọn' : unavailable.has(g.champion) ? 'Đã bị lấy hoặc khóa' : champion ? 'Vị trí đã có tướng' : view?.goal_eligibility?.[g.champion] === false ? 'Thiếu dữ liệu vị trí' : 'Còn mở'
                return <div className="board-goal" key={g.champion}><span title={label(g.champion)} aria-label={`${label(g.champion)} · ${status}`} role="img"><Portrait name={g.champion} lookup={lookup} small /><small>{status}</small></span>{!lockedSettings && <button type="button" disabled={busy} aria-label={`Bỏ mục tiêu ${label(g.champion)}`} onClick={() => setting('pick_goals',goals.filter(t => t.champion !== g.champion))}>×</button>}</div>
              })}
              {!lockedSettings && goals.length < 5 && <button className="goal-add" aria-haspopup="dialog" aria-label={`Thêm mục tiêu ${ROLE[role]} bên ${side === 'blue' ? 'xanh' : 'đỏ'}`} disabled={busy} onClick={() => {setGoalRole(role); setGoalSearch(''); goalDialog.current?.showModal()}}>+ Mục tiêu</button>}
            </div>}
          </div> })}</div>
          <div className="team-footer">{Object.keys(game?.picks[side] || {}).length}/5 vị trí <span>Kéo thả tướng để đổi đường · Menu hỗ trợ bàn phím/chạm</span></div>
        </section>)}
          <div className="draft-legend" aria-label="Chú thích ký hiệu trạng thái gợi ý">
            <span className="legend-title">Ký hiệu:</span>
            <span><StatusGlyph kind="lock" /> Giữ cặp trước pha cấm</span>
            <span><StatusGlyph kind="warn" /> Thiếu đối đầu</span>
            <span><StatusGlyph kind="sparse" /> Ít mẫu (&lt;5 ván)</span>
            <span><StatusGlyph kind="missing" /> Chưa có mẫu cặp gần đây / ngoài cặp</span>
          </div>
        </div>

        <dialog ref={goalDialog} className="goal-picker" onClose={() => setGoalRole(null)} aria-labelledby="goal-picker-title">
          <header><h2 id="goal-picker-title">Mục tiêu · {goalRole && ROLE[goalRole]}</h2><button className="quiet" aria-label="Đóng" onClick={() => goalDialog.current?.close()}>×</button></header>
          <input autoFocus aria-label="Tìm tướng mục tiêu" placeholder="Tìm tướng…" value={goalSearch} onChange={e => setGoalSearch(e.target.value)} />
          {goalRole && <div className="goal-options">{goalOptions.map(c => <button key={c.name} type="button" title={c.label} aria-label={c.label} disabled={busy || lockedSettings || goals.length >= 5} onClick={() => {goalDialog.current?.close(); setting('pick_goals',[...goals,{champion:c.name,role:goalRole}])}}><Portrait name={c.name} lookup={lookup} /></button>)}{!goalOptions.length && <p>Không tìm thấy tướng.</p>}</div>}
        </dialog>
        <section className={`panel recommendations ${archive || !turn ? 'no-manual' : ''}`} aria-label="Gợi ý từ hệ thống"><div className="recommend-heading"><div><h2>{archive ? 'Bản ghi đã hoàn tất' : turn ? `Gợi ý ${turn.action === 'ban' ? 'cấm' : 'chọn'}` : 'Sẵn sàng cho ván tiếp theo'}</h2></div></div>
          {!archive && turn && <>
            <div className="recommend-meta"><span>Top {view?.recommendations.length || 0} · {turn.action === 'ban' ? (session.settings.ban_strategy === 'series' && turn.turn <= 6 ? 'Lượt cấm của đội trong series và trên patch' : session.settings.ban_strategy !== 'legacy' ? `${goals.length && !view?.missing_plan_roles?.length && turn.side === session.settings.plan_side ? 'Bảo vệ kế hoạch · ' : ''}Tác động của lượt cấm lên ${names[turn.side === 'blue' ? 'red' : 'blue']}` : 'Ưu tiên theo lịch sử (Legacy)') : view?.configuration.lane_review_policy ? (session.settings.plan_next ? 'Xét giữ cặp và phương án lượt sau' : 'Xét giữ cặp, rồi điểm tổng') : 'Điểm ưu tiên, không phải % thắng'}</span>{turn.action === 'pick' && <select aria-label="Lọc vị trí gợi ý" value={onlyRole || ''} disabled={busy} onChange={e => void submit('/draft/view', session, {}, (e.target.value || null) as Role | null)}><option value="">Mọi vị trí trống</option>{ROLES.filter(r => !game?.picks[turn.side][r]).map(r => <option key={r} value={r}>{ROLE[r]}</option>)}</select>}</div>
              <div className="candidate-list">
                {view?.recommendations.map((row, index) => {
                  const statusBadge: { kind: 'lock' | 'warn' | 'sparse' | 'missing'; tip: string } | null = row.pair_reservation?.status === 'secure_now'
                    ? { kind: 'lock', tip: 'Giữ cặp trước pha cấm' }
                    : (row.role === 'bot' || row.role === 'sup') && row.pair_reservation?.pair_evidence?.games === 0
                      ? { kind: 'missing', tip: 'Cặp chưa có mẫu gần đây' }
                      : row.evidence_status === 'sparse_candidate'
                        ? { kind: 'sparse', tip: 'Ít mẫu (<5 ván)' }
                        : row.ban_evidence?.requires_review
                          ? { kind: 'missing', tip: 'Thiếu mẫu ngoài cặp' }
                          : row.review_required
                            ? { kind: 'warn', tip: 'Thiếu dữ liệu đối đầu' }
                            : null
                  return <button key={`${row.champion}:${row.role}`} data-testid={`candidate-${index}`} className={`candidate ${!manual && selected?.champion === row.champion && selected.role === row.role ? 'selected' : ''}`} disabled={busy} onClick={() => { const deselect = !manual && selected?.champion === row.champion && selected.role === row.role; setManual(false); setSelected(deselect ? null : row); setInspection(null); setInspectorOpen(!deselect) }}>
                  <div className="candidate-heading">
                    <span className="rank">{String(index + 1).padStart(2, '0')}</span>
                    <Portrait name={row.champion} lookup={lookup} small />
                    <div className="candidate-copy"><strong>{label(row.champion)}</strong>{statusBadge && <StatusGlyph kind={statusBadge.kind} title={statusBadge.tip} />}</div>
                    <b className="candidate-score">{turn.action === 'pick' ? pickOrderPoints(row) : points(row)}<small>{turn.action === 'ban' ? 'điểm ban' : row.continuation ? 'điểm hai lượt' : row.pair_reservation?.protected_score != null ? 'điểm giữ cặp' : 'điểm tổng'}</small></b>
                    <small className="candidate-sample">{roleSample(row) || banSummary(row, session.settings.ban_strategy)}</small>
                  </div>
                  <div className="candidate-evidence">
                    {laneSummary(row) && <small className="lane-summary" title={laneSummary(row) || ''}>{laneSummary(row)}</small>}
                    {row.lane_partner_sample && <small title={`Ghép với ${label(row.lane_partner_sample.ally)}: ${row.lane_partner_sample.games}/${row.lane_partner_sample.anchor_games} ván của đồng đội (${row.lane_partner_sample.wins} thắng)`}>Cùng {label(row.lane_partner_sample.ally)}: {row.lane_partner_sample.games}/{row.lane_partner_sample.anchor_games}v{row.lane_partner_sample.games > 0 && ` (${row.lane_partner_sample.wins}T)`}</small>}
                    {row.continuation && <small title={`Lượt sau dự kiến: ${label(row.continuation.champion)} (${ROLE[row.continuation.role]}) · ${row.continuation.recent} ván gần đây, ${row.continuation.season} ván trước đó trong mùa · điểm riêng ${points(row)}${row.continuation.intervening > 0 ? ` · dự phòng: ${row.continuation.fallback ? label(row.continuation.fallback) : 'hết mẫu'}` : ''}`}>Sau: {label(row.continuation.champion)} ({ROLE[row.continuation.role]}) · {row.continuation.recent}+{row.continuation.season}v{row.continuation.intervening > 0 && row.continuation.fallback ? ` · DP: ${label(row.continuation.fallback)}` : ''}</small>}
                    {turn.action === 'ban' && row.opponent_pick_scenario?.leading_remaining && <small title={`Sau khi cấm, ${label(row.opponent_pick_scenario.leading_remaining)} còn mở ở lượt ${row.opponent_pick_scenario.slot} của đối thủ`}>Địch còn: {label(row.opponent_pick_scenario.leading_remaining)} ({row.opponent_pick_scenario.slot})</small>}
                    {row.plan_matchup && <small>Kế hoạch vs {label(row.plan_matchup.target)}: {row.plan_matchup.wins}/{row.plan_matchup.games}T</small>}
                    {row.user_preference && <small>Ưu tiên theo kế hoạch</small>}
                    {row.series_opening && <small>Ván trước cấm {row.series_opening.previous} · đúng lượt {row.series_opening.slot}</small>}
                    {row.pair_reservation?.protected_score != null && <small>Điểm giữ cặp: {row.pair_reservation.protected_score.toLocaleString('vi-VN')}</small>}
                    {row.pair_reservation?.ban_window && row.pair_reservation.supported_partner_count !== undefined && <small>{row.pair_reservation.supported_partner_count} đối tác mở · còn {row.pair_reservation.worst_case_partners_remaining} nếu bị cấm</small>}
                  </div>
                </button>
                })}
              </div>
              {!view?.recommendations.length && <p className="empty-copy">Không có gợi ý đủ điều kiện trong pool này. Bạn có thể chọn tay.</p>}
              {view?.opening_context && <details className="opening-context" data-testid="opening-context"><summary>{view.opening_context.actor_has_first_pick ? 'Bên chọn trước' : 'Bên chọn sau'} · {view.opening_context.slot} · {view.opening_context.consecutive_own_picks} lượt chọn liên tiếp</summary><p>Trước khối chọn kế tiếp của bạn, đối thủ có {view.opening_context.opponent_picks_before_next_block} lượt pick và {view.opening_context.opponent_bans_before_next_block} lượt ban. Màu phe độc lập với quyền chọn trước.</p><p><strong>Hiện diện lịch sử còn mở:</strong> {view.opening_context.open_priorities.map(p => `${p.champion} (${percent(p.presence)}, n=${p.role_games})`).join(' · ') || 'Chưa có ứng viên đủ điều kiện'}. Đây không phải nhãn Tier 1 đã xác nhận.</p><p><strong>Cặp bot–sup đủ mẫu còn khả dụng ({view.opening_context.supported_bot_pair_count}):</strong></p>{view.opening_context.supported_bot_pairs.map(p => <p key={`${p.bot}:${p.support}`}>{p.bot} + {p.support} · n={p.games} · {p.can_complete_this_block ? 'Có thể hoàn tất trong khối chọn hiện tại' : 'Cần chờ lượt sau để lấy đủ cặp'}</p>)}<p>Đường dưới có thể là AD hoặc AP. Cặp dựa vào role/lịch sử, chưa xác nhận cơ chế phối hợp hay lợi thế thắng; hiện chưa có phép đo tách sát thương vật lý/phép để đánh giá cân bằng sát thương Pro.</p></details>}
              {turn.action === 'ban' && view?.ban_pool_evidence && <details className="ban-history-pool" data-testid="ban-history-pool"><summary>Lịch sử ban độc lập · {view.ban_pool_evidence.candidates.length} tướng còn mở</summary><p className="micro">Patch {view.ban_pool_evidence.patch} · {view.ban_pool_evidence.games} trận · tối thiểu {view.ban_pool_evidence.minimum_ban_games} trận bị ban. Danh sách này chưa cộng vào điểm gợi ý. Tướng ngoài pool ngữ cảnh vẫn có thể xem xét khi chọn tay.</p>{view.ban_pool_evidence.candidates.map(c => <p className="micro" key={c.champion}><strong>{label(c.champion)}</strong> · {c.ban_games} trận ban · pha đầu {c.phase1_ban_games}, pha sau {c.phase2_ban_games}{c.outside_contextual_pool ? ' · ngoài pool ngữ cảnh' : ''}</p>)}</details>}
            <div className="action-row">
              <button className={`primary ${turn.side}`} disabled={busy || !selected} onClick={() => void submit('/draft/action', session, { champion: selected?.champion, role: turn.action === 'pick' ? selected?.role : null })}>{busy && !automating ? 'Đang tính…' : `${turn.action === 'ban' ? 'Cấm' : 'Chọn'} ${selected ? label(selected.champion) : 'tướng'}${selected?.role ? ` · ${ROLE[selected.role]}` : ''}`}</button>
              {automating ? <button className="outline" onClick={() => { autoRef.current = false; setAutoSide(null) }}>Dừng tự động</button> : <button className="outline" disabled={busy || !view?.recommendations.length} onClick={() => { setAutoSide(null); void autoGame() }}>Tự draft cả ván</button>}
              <div className="auto-side-row">
                <button type="button" className={`outline auto-side-btn blue ${autoSide === 'blue' ? 'active' : ''}`} disabled={busy && autoSide !== 'blue'} aria-pressed={autoSide === 'blue'} onClick={() => toggleAutoSide('blue')}>{autoSide === 'blue' ? '✓ Auto Xanh (đang bật)' : 'Auto Xanh'}</button>
                <button type="button" className={`outline auto-side-btn red ${autoSide === 'red' ? 'active' : ''}`} disabled={busy && autoSide !== 'red'} aria-pressed={autoSide === 'red'} onClick={() => toggleAutoSide('red')}>{autoSide === 'red' ? '✓ Auto Đỏ (đang bật)' : 'Auto Đỏ'}</button>
              </div>
            </div>
          </>}
          {archive && <p className="empty-copy">Ván này chỉ để xem lại. Chọn ván {activeIndex + 1} để tiếp tục thao tác.</p>}
          {!archive && !turn && view && <div className="complete-state"><span className="complete-mark">✓</span><div><strong>{view.series_complete ? 'Đủ 5 ván draft Fearless' : 'Đội hình đã đủ 5 vị trí'}</strong><p>Chọn đội đi trước và bấm sang ván ở phần thiết lập bên trên.</p></div></div>}
        </section>

        {!archive && turn && <section className="panel manual-choice" aria-label="Chọn tướng thủ công"><h2>Chọn tay</h2>
          <div className="manual-controls"><label>Tìm tướng<input aria-label="Tìm tướng" value={search} onChange={e => setSearch(e.target.value)} placeholder="Tên tướng…" /></label></div>
          {turn.action === 'pick' && <><label>Vị trí khi chọn tay<select aria-label="Vị trí chọn tay" value={manualRoleOverride || ''} disabled={busy} onChange={e => setManualRoleOverride((e.target.value || null) as Role | null)}><option value="">Tự xếp theo lịch sử</option>{ROLES.filter(r => !game?.picks[turn.side][r]).map(r => <option key={r} value={r}>{ROLE[r]}</option>)}</select></label><p className="placement-note" data-testid="manual-placement">{manualRoleOverride ? `Bạn chỉ định ${ROLE[manualRoleOverride]} · ${chosenRoleGames} lần quan sát trong phiên. Vị trí bot không bắt buộc là xạ thủ AD; thiếu mẫu không tạo điểm giả.` : manualName ? manualPlacement ? `Tự xếp ${ROLE[manualPlacement.role]} · ${manualPlacement.games} lần quan sát. Bỏ qua các vị trí đã có tướng; có thể kéo đổi sau khi chọn.` : 'Không có vị trí đã quan sát còn trống. Có thể chỉ định vị trí tay hoặc kéo đổi đội hình.' : 'Tự xếp theo lịch sử. Có thể chỉ định Đường dưới để chọn AP bot khi các vị trí khác vẫn trống.'}</p></>}
          <div className="champion-grid">{catalog?.champions.filter(c => `${c.label} ${c.name}`.toLocaleLowerCase().includes(search.toLocaleLowerCase())).map(c => <button key={c.name} title={unavailable.has(c.name) ? 'Đã cấm, chọn hoặc khóa Fearless' : c.label} className={manualName === c.name ? 'selected' : ''} disabled={busy || unavailable.has(c.name)} onClick={() => { const deselect = manual && manualName === c.name; setManual(true); setManualName(deselect ? '' : c.name); setManualRoleOverride(null); setSelected(null); setInspection(null); setInspectorOpen(!deselect) }}><Portrait name={c.name} lookup={lookup} small /><span>{c.label}</span></button>)}</div>
          <div className="action-row"><button className={`primary ${turn.side}`} disabled={busy || !manualName || (turn.action === 'pick' && !manualRole)} onClick={() => void submit('/draft/action', session, { champion: manualName, role: turn.action === 'pick' ? manualRoleOverride : null })}>{turn.action === 'ban' ? 'Xác nhận cấm' : 'Xác nhận chọn'} {manualName ? label(manualName) : 'tướng'}{turn.action === 'pick' && manualRole ? ` · ${ROLE[manualRole]}` : ''}</button></div>
        </section>}

        {view?.post_draft_analysis?.[displayIndex] && (() => {
          const analysis = view.post_draft_analysis![displayIndex]!
          const wp = analysis.win_probability
          const bluePct = wp ? +(wp.blue * 100).toFixed(1) : 50
          const redPct = wp ? +(wp.red * 100).toFixed(1) : 50
          return <section className="panel post-draft-panel" data-testid="post-draft-analysis" aria-label="Phân tích sau Cấm/Chọn">
            <div className="section-line">
              <div><h2>Tổng kết đội hình · Ván {displayIndex + 1}</h2></div>
            </div>
            {wp && <div className="post-draft-winbar">
              <div className="winbar-labels">
                <strong className="blue-text">{names.blue} (Xanh) · {bluePct}%</strong>
                <span className="micro">Ước lượng theo meta hiện tại · {wp.source}</span>
                <strong className="red-text">{redPct}% · {names.red} (Đỏ)</strong>
              </div>
              <div className="winbar-track" role="img" aria-label={`Xanh ${bluePct}%, Đỏ ${redPct}%`}>
                <div className="winbar-fill blue" style={{ width: `${bluePct}%` }} />
                <div className="winbar-fill red" style={{ width: `${redPct}%` }} />
              </div>
              <p className="micro">{wp.notice}{wp.ml_reference ? ` · Đối chiếu mô hình ML đóng băng (${wp.ml_reference.model_name}, tập train cũ, acc ${(wp.ml_reference.test_accuracy * 100).toFixed(2)}%): Xanh ${(wp.ml_reference.blue * 100).toFixed(1)}% – Đỏ ${(wp.ml_reference.red * 100).toFixed(1)}%.` : ''}</p>
            </div>}
            <div className="post-draft-split">
              {(['blue', 'red'] as Side[]).map(side => {
                const s = analysis.sides[side]
                const other = analysis.sides[side === 'blue' ? 'red' : 'blue']
                const earlyLanes = analysis.lanes
                  .filter(l => l.lane_tempo?.early_edge === side)
                  .map(l => `${l.role_label} (${label(side === 'blue' ? l.blue_champion : l.red_champion)})`)
                const lateLanes = analysis.lanes
                  .filter(l => l.lane_tempo?.late_edge === side)
                  .map(l => `${l.role_label} (${label(side === 'blue' ? l.blue_champion : l.red_champion)})`)
                const keyH2h = analysis.lanes
                  .filter(l => l.advantage_side === side)
                  .map(l => l.role_label)
                const gdBetter = s.team_gd15_mean != null && other.team_gd15_mean != null && (s.team_gd15_mean - other.team_gd15_mean) >= 150
                const lateBetter = (s.late_share - other.late_share) >= 0.018
                return <article key={side} className={`tempo-col ${side}`}>
                  <div className="tempo-head">
                    <h3>{s.team_name} · {side === 'blue' ? 'Phe Xanh' : 'Phe Đỏ'}</h3>
                    <span className={`tempo-badge ${s.profile}`}>{s.label}</span>
                  </div>
                  <div className="tempo-metrics">
                    <div><small>Chênh vàng 15p TB</small><strong>{s.team_gd15_mean != null ? `${s.team_gd15_mean > 0 ? '+' : ''}${Math.round(s.team_gd15_mean)}g` : '-'}</strong></div>
                    <div><small>Ưu thế &lt;30p</small><strong>{percent(s.early_share)}</strong><small className="sub-stat">LS 5 tướng: {percent(s.early_wr)}</small></div>
                    <div><small>Ưu thế ≥35p</small><strong>{percent(s.late_share)}</strong><small className="sub-stat">LS 5 tướng: {percent(s.late_wr)}</small></div>
                    <div><small>Thời lượng TB</small><strong>{s.avg_duration_min != null ? `${s.avg_duration_min}p` : '-'}</strong></div>
                  </div>
                  <ul className="tempo-points">
                    <li><strong>Lợi thế tổng thể:</strong> {gdBetter ? `Đi đường 15p mạnh hơn (${s.team_gd15_mean! > 0 ? '+' : ''}${Math.round(s.team_gd15_mean!)}g), nên ép nhịp sớm` : lateBetter ? `Mạnh hơn ở mốc trận dài ≥35p (${percent(s.late_share)}), thuận lợi khi kéo dài` : `Nhịp độ khá cân bằng so với đối thủ`}</li>
                    <li><strong>Đường nhỉnh đầu trận (15p):</strong> {earlyLanes.length ? earlyLanes.join(', ') : 'Chưa có đường vượt trội rõ'}</li>
                    <li><strong>Đường mạnh cuối trận (≥35p):</strong> {lateLanes.length ? lateLanes.join(', ') : 'Tương đương đối thủ'}</li>
                    {keyH2h.length > 0 && <li><strong>Điểm tựa kèo 1v1 đủ mẫu:</strong> {keyH2h.join(', ')}</li>}
                    {s.cluster && <li><strong>Nhóm đội hình (K-Means):</strong> {s.cluster.label}</li>}
                  </ul>
                  <p className="tempo-advice"><strong>Lối đánh đề xuất:</strong> {s.recommendation}</p>
                </article>
              })}
            </div>
            <div className="post-draft-lanes">
              <h3>Đối chiếu chi tiết 5 đường (Nhịp độ cá nhân từng tướng & Kèo 1v1)</h3>
              <div className="lanes-table-wrap">
                <table className="lanes-table">
                  <thead><tr><th>Vị trí</th><th>{names.blue} vs {names.red}</th><th>Nhịp độ cá nhân (Đầu trận vs Cuối trận)</th><th>Kèo 1v1 (Pro / Rank)</th><th>Điểm tựa 1v1</th></tr></thead>
                  <tbody>
                    {analysis.lanes.map(l => <tr key={l.role}>
                      <td><strong>{l.role_label}</strong></td>
                      <td><span className="lane-pair"><b className="blue-text">{label(l.blue_champion)}</b> <small>vs</small> <b className="red-text">{label(l.red_champion)}</b></span></td>
                      <td>{l.lane_tempo ? <div className="lane-tempo-cell"><span className={`tempo-tag ${l.lane_tempo.early_edge}`}>{l.lane_tempo.early_note}</span><span className={`tempo-tag ${l.lane_tempo.late_edge}`}>{l.lane_tempo.late_note}</span></div> : '-'}</td>
                      <td><div className="lane-h2h-cell">
                        {(() => {
                          const statLine = (tag: string, games: number, wins: number | undefined, wr: number | null, gd15: number | null, emptyText: string) => {
                            if (games <= 0) return <small><b>{tag}:</b> {emptyText}</small>
                            const wrTone = wr != null ? (wr > 0.505 ? 'blue-stat' : wr < 0.495 ? 'red-stat' : 'even-stat') : 'even-stat'
                            const gdTone = gd15 != null ? (gd15 > 0 ? 'blue-stat' : gd15 < 0 ? 'red-stat' : 'even-stat') : ''
                            return <small>
                              <b>{tag}:</b>{' '}
                              {games >= 5
                                ? <>{games} ván · <span className={wrTone}>Xanh {percent(wr)}</span></>
                                : <span className={wrTone}>Xanh thắng {wins ?? 0}/{games} ván</span>}
                              {gd15 != null && <> · <span className={gdTone}>GD15 {gd15 > 0 ? '+' : ''}{Math.round(gd15)}</span></>}
                            </small>
                          }
                          return <>
                            {statLine(`Pro (${view?.scope.lookback_days || 60}n)`, l.pro_games, l.pro_blue_wins, l.pro_blue_wr, l.pro_gd15_blue, 'Chưa có mẫu')}
                            {l.pro_games < 5 && (l.pro_all_games || 0) > l.pro_games && statLine('Pro (2025-2026)', l.pro_all_games || 0, l.pro_all_blue_wins, l.pro_all_blue_wr ?? null, l.pro_all_gd15_blue ?? null, '-')}
                            {statLine('Rank', l.rank_games, l.rank_blue_wins, l.rank_blue_wr, l.rank_gd15_blue, '-')}
                          </>
                        })()}
                      </div></td>
                      <td><span className={`lane-pill ${l.sample_status === 'insufficient' ? 'insufficient' : l.advantage_side}`}>{l.sample_status === 'insufficient' ? 'Ít mẫu 1v1' : l.advantage_side === 'blue' ? `Điểm tựa ${names.blue}` : l.advantage_side === 'red' ? `Điểm tựa ${names.red}` : 'Cân bằng'}</span></td>
                    </tr>)}
                  </tbody>
                </table>
              </div>
            </div>
            <p className="micro">{analysis.disclaimer}</p>
          </section>
        })()}

        <section className="panel timeline"><div className="section-line"><h2>Diễn biến ván {displayIndex + 1}</h2></div><p className="micro">Bấm vào từng lượt để xem lại căn cứ tại thời điểm đó.</p><div className="timeline-grid">{view?.schedule.map(step => { const move = game?.history[step.turn - 1]; return <button key={step.turn} className={`timeline-step ${step.side} ${move ? 'done' : ''} ${turn?.turn === step.turn ? 'now' : ''}`} disabled={busy || !move} onClick={() => void inspectTurn(step.turn)} title={move ? `${names[step.side]} ${step.action} ${step.number}: ${label(move.champion)}` : `Lượt ${step.turn}`}><span>{step.turn.toString().padStart(2, '0')} · {step.action === 'ban' ? 'B' : 'P'}{step.number}</span>{move ? <Portrait name={move.champion} lookup={lookup} small /> : <i>-</i>}</button> })}</div></section>
      </main>

      {!inspectorOpen && (selected || manualName || inspection) && <button className="outline inspector-reopen" onClick={() => setInspectorOpen(true)}>Mở hiểu lựa chọn</button>}
      {inspectorOpen && <Inspector onClose={() => setInspectorOpen(false)} advice={inspection ? inspection.advice : archive || manual && manualName ? null : selected} title={inspection ? `${label(inspection.move.champion)} · lượt ${inspection.move.turn}` : archive ? `Lịch sử ván ${displayIndex + 1}` : manual && manualName ? label(manualName) : selected ? label(selected.champion) : 'Vì sao chọn tướng này?'} notice={inspection?.notice || (archive ? 'Bấm một lượt ban/pick trong lịch sử để xem căn cứ tại thời điểm đó.' : manual && manualName ? 'Đây là lựa chọn tay. Sau khi chọn, bấm vào lượt trong lịch sử để xem bằng chứng nếu có.' : undefined)} />}
    </div>
    <footer className="page-footer"><span>DRAFTLAB <b>·</b> Minh họa ứng dụng khoa học dữ liệu</span><span>Công thức hiện hành · Rank chỉ là bằng chứng bổ sung · Không tối ưu toàn BO5</span></footer>
  </div>
}

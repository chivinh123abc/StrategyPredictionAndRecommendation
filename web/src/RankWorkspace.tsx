import { useEffect, useMemo, useState } from 'react'
import ChampionPortrait from './ChampionPortrait'
import { request } from './api'
import type { RankCatalog, RankFilters, RankResult, RankRow, Role } from './types'

const ROLE: Record<Role, string> = {top: 'Top', jng: 'Rừng', mid: 'Mid', bot: 'Đường dưới', sup: 'Hỗ trợ'}
const defaults: RankFilters = {role: 'top', platform: 'ALL', patch: 'ALL', queue: null, tier_floor: null, champion: null, opponent: null, min_games: 5, sort: 'games', limit: 30}
const percent = (value: number) => `${(value * 100).toFixed(1)}%`
const number = (value: unknown) => typeof value === 'number' ? `${value > 0 ? '+' : ''}${Math.round(value).toLocaleString('vi-VN')}` : '—'
const shortDate = (value: string | null) => value ? new Date(value).toLocaleDateString('vi-VN') : '—'
const key = (row: RankRow) => `${row.champion_id}:${row.opponent_id ?? 'all'}:${row.queue}:${row.tier_floor}`

function saveFile(name: string, data: string, type: string) {
  const url = URL.createObjectURL(new Blob([data], {type}))
  const anchor = document.createElement('a')
  anchor.href = url; anchor.download = name; anchor.click(); URL.revokeObjectURL(url)
}

function MatchupIcons({row, images}: {row: RankRow; images: Map<string, string>}) {
  return <span className="rank-icons">
    <ChampionPortrait name={row.champion} image={images.get(row.champion)} small />
    {row.opponent && <ChampionPortrait name={row.opponent} image={images.get(row.opponent)} small />}
  </span>
}

function Details({row, images}: {row: RankRow; images: Map<string, string>}) {
  const metrics = [['gold_diff_10', 'Vàng · phút 10'], ['gold_diff_15', 'Vàng · phút 15'], ['xp_diff_10', 'XP · phút 10'], ['xp_diff_15', 'XP · phút 15'], ['cs_diff_10', 'CS · phút 10'], ['cs_diff_15', 'CS · phút 15']]
  return <aside className="panel rank-details" aria-label="Chi tiết kèo Rank">
    <span className="eyebrow">ĐỌC BẰNG CHỨNG</span>
    <div className="rank-heading"><MatchupIcons row={row} images={images} /><h2>{row.champion}</h2></div><p className="muted">{row.opponent ? `Gặp ${row.opponent}` : 'Gộp các đối thủ đã gặp'} · {ROLE[row.role]}</p>
    <div className="rank-detail-stats"><div><span>Số trận</span><strong>{row.games}</strong></div><div><span>Thắng cả trận</span><strong>{percent(row.winrate)}</strong></div></div>
    <p className="micro">Wilson CI95: {percent(row.ci95_wilson[0])}–{percent(row.ci95_wilson[1])}. Đây là tỷ lệ thắng lịch sử của đội có tướng này.</p>
    {row.games < 5 && <p className="warning" data-testid="rank-sparse-warning">Chỉ có {row.games} trận, dưới ngưỡng hiển thị làm việc 5 trận. Không kết luận kèo tốt từ winrate cao.</p>}
    <div className="rank-table-scroll"><table className="source-table"><thead><tr><th>Chỉ số</th><th>Trung bình</th><th>n / CI95</th></tr></thead><tbody>{metrics.map(([metric, label]) => <tr key={metric}><td>{label}</td><td>{number(row[`${metric}_mean`])}</td><td><span>n={String(row[`${metric}_n`] ?? 0)}</span><small>{number(row[`${metric}_mean_ci95_low`])} … {number(row[`${metric}_mean_ci95_high`])}</small></td></tr>)}</tbody></table></div>
    <p className="micro">Chênh lệch = người chọn tướng trừ người đối diện cùng role. “—” là chưa có đủ phép đo để tính. CI trung bình dùng Student-t theo các trận quan sát.</p>
    <details><summary>Nguồn của hàng này</summary><p>Máy chủ: {row.platforms.join(', ')}.</p><p>Patch: {row.patches.join(', ')}.</p><p>Queue: {row.queue} · Ngưỡng bậc: {row.tier_floor}+ tại lúc kiểm tra gần trận, chưa xác minh rank lịch sử chính xác.</p></details>
  </aside>
}

export default function RankWorkspace() {
  const [catalog, setCatalog] = useState<RankCatalog | null>(null)
  const [filters, setFilters] = useState<RankFilters>(defaults)
  const [result, setResult] = useState<RankResult | null>(null)
  const [selected, setSelected] = useState<RankRow | null>(null)
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const [retry, setRetry] = useState(0)
  const [reload, setReload] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    setBusy(true); setCatalog(null); setResult(null); setSelected(null); setError('')
    request<RankCatalog>('/rank/catalog', undefined, controller.signal)
      .then(data => { if (!controller.signal.aborted) { setFilters({...defaults, queue: data.queues[0] || null, tier_floor: data.tier_floors[0] || null}); setCatalog(data); if (data.status === 'no_data') setBusy(false) } })
      .catch(reason => { if (!controller.signal.aborted) { setError(reason instanceof Error ? reason.message : 'Không đọc được dữ liệu Rank.'); setBusy(false) } })
    return () => controller.abort()
  }, [reload])

  useEffect(() => {
    if (!catalog || catalog.status === 'no_data') return
    const controller = new AbortController()
    setBusy(true); setResult(null); setSelected(null); setError('')
    request<RankResult>('/rank/matchups', {...filters, snapshot_id: catalog.snapshot_id}, controller.signal)
      .then(data => { if (!controller.signal.aborted) { setResult(data); setSelected(data.rows[0] || null) } })
      .catch(reason => { if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : 'Không đọc được bảng đối đầu.') })
      .finally(() => { if (!controller.signal.aborted) setBusy(false) })
    return () => controller.abort()
  }, [catalog, filters, retry])

  function change<K extends keyof RankFilters>(name: K, value: RankFilters[K]) {
    setResult(null); setSelected(null); setBusy(true)
    setFilters(current => ({...current, [name]: value, ...(name === 'role' ? {champion: null, opponent: null} : {})}))
  }
  const images = useMemo(() => new Map(catalog?.champions.map(c => [c.name, c.image])), [catalog])
  const choices = catalog?.champions.filter(c => c.roles.includes(filters.role)) || []
  const sortedBy = {games: 'số trận', winrate: 'winrate lịch sử', win_ci95_low: 'cận dưới Wilson 95%', gold_diff_15_mean: 'chênh vàng phút 15'}[filters.sort]
  function exportJson() {
    if (result) saveFile('draft-lab-rank.json', JSON.stringify({schema: 'rank-workspace-export-v1', ...result, selected, interpretation: 'Observed statistics, not predicted win probability or causal counter.'}, null, 2), 'application/json')
  }
  function exportCsv() {
    if (!result) return
    const fields = ['champion', 'opponent', 'role', 'games', 'wins', 'winrate', 'win_ci95_low', 'win_ci95_high', 'gold_diff_15_n', 'gold_diff_15_mean', 'gold_diff_15_mean_ci95_low', 'gold_diff_15_mean_ci95_high']
    const quote = (value: unknown) => `"${String(value ?? '').replaceAll('"', '""')}"`
    const lines = [fields.join(','), ...result.rows.map(row => fields.map(field => quote(row[field])).join(','))]
    saveFile('draft-lab-rank.csv', '\ufeff' + lines.join('\r\n'), 'text/csv;charset=utf-8')
  }
  return <div className="app rank-app">
    <header className="topbar"><a className="brand" href="#"><span>DRAFT<span className="brand-light">LAB</span><small>RANK WORKSPACE</small></span></a><div className="header-note">Solo Queue <span className="dot">·</span> Thống kê đối đầu</div><div className="header-actions"><button className="quiet" disabled={!result || busy} onClick={exportCsv}>↓ CSV</button><button className="outline" disabled={!result || busy} onClick={exportJson}>↓ Xuất bảng JSON</button></div></header>
    <div className="page-title"><div><span className="eyebrow">BẰNG CHỨNG TỪ XẾP HẠNG ĐƠN</span><h1>Hiểu kèo trước khi chọn.</h1><p>Chọn đối thủ cùng vị trí để tìm lựa chọn có dữ liệu, hoặc xem tổng quan tướng theo role.</p></div>{catalog && <div className="data-stamp" data-testid="rank-source"><span className="status-dot" />{catalog.sources.rank_games.toLocaleString('vi-VN')} trận Rank<small>{shortDate(catalog.played_from)} – {shortDate(catalog.played_through)} · Snapshot cố định</small></div>}</div>
    <p className="rank-notice">Kết quả quan sát của cả đội, không phải dự đoán thắng hay counter đã xác nhận. Ngưỡng mẫu chỉ dùng lọc hiển thị; Pro và Rank giữ nguồn riêng.</p>
    {error && <div className="error-banner" role="alert"><span>{error}</span><button onClick={() => { if (catalog) setRetry(value => value + 1); else setReload(value => value + 1) }}>Thử lại</button><button onClick={() => setReload(value => value + 1)}>Tải lại snapshot</button></div>}
    {catalog?.status === 'no_data' && <div className="panel"><h2>Chưa có snapshot Rank</h2><p className="muted">Không có dữ liệu để tạo bảng đối đầu. Cần nạp bản snapshot đã chốt cho ứng dụng.</p></div>}
    <div className="rank-workspace">
      <aside className="panel rank-filters" aria-label="Bộ lọc Rank"><span className="eyebrow">THIẾT LẬP BỘ LỌC</span><h2>Kèo của bạn</h2>
        <label>Vị trí<select aria-label="Vị trí Rank" value={filters.role} disabled={!catalog?.champions.length} onChange={event => change('role', event.target.value as Role)}>{Object.entries(ROLE).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
        <label>Đối thủ cùng vị trí<select aria-label="Đối thủ Rank" value={filters.opponent || ''} disabled={!catalog?.champions.length} onChange={event => change('opponent', event.target.value || null)}><option value="">Chưa chọn đối thủ</option>{choices.map(c => <option key={c.name} value={c.name}>{c.name}</option>)}</select></label>
        <label>Tướng của bạn · tùy chọn<select aria-label="Tướng của bạn Rank" value={filters.champion || ''} disabled={!catalog?.champions.length} onChange={event => change('champion', event.target.value || null)}><option value="">Tất cả lựa chọn</option>{choices.map(c => <option key={c.name} value={c.name}>{c.name}</option>)}</select></label>
        <div className="setup-divider" />
        <label>Máy chủ<select aria-label="Máy chủ Rank" value={filters.platform} disabled={!catalog} onChange={event => change('platform', event.target.value)}><option value="ALL">Tất cả máy chủ đã thu</option>{catalog?.platforms.map(value => <option key={value}>{value}</option>)}</select></label>
        <label>Patch<select aria-label="Patch Rank" value={filters.patch} disabled={!catalog} onChange={event => change('patch', event.target.value)}><option value="ALL">Tất cả patch đã thu</option>{catalog?.patches.map(value => <option key={value}>{value}</option>)}</select></label>
        <label>Hàng chờ<select aria-label="Queue Rank" value={filters.queue || ''} disabled={!catalog?.queues.length} onChange={event => change('queue', event.target.value)}>{catalog?.queues.map(value => <option key={value} value={value}>{value === '420' ? 'Solo Queue · 420' : value}</option>)}</select></label>
        <label>Ngưỡng bậc được xác nhận<select aria-label="Ngưỡng bậc Rank" value={filters.tier_floor || ''} disabled={!catalog?.tier_floors.length} onChange={event => change('tier_floor', event.target.value)}>{catalog?.tier_floors.map(value => <option key={value} value={value}>{value}+ · snapshot gần trận</option>)}</select></label>
        <p className="micro">Đây là bậc lúc kiểm tra gần trận, chưa xác minh rank lịch sử chính xác. Không có bộ lọc Diamond/Challenger riêng nếu dữ liệu chưa tách nhóm đó.</p>
      </aside>
      <main className="rank-results panel" aria-label="Kết quả Rank" aria-busy={busy}>
        <div className="section-line"><div><span className="eyebrow">{filters.opponent || filters.champion ? 'KÈO CÓ HƯỚNG' : 'TỔNG QUAN THEO VỊ TRÍ'}</span><h2>{filters.opponent ? `Lựa chọn khi gặp ${filters.opponent}` : filters.champion ? `Các kèo của ${filters.champion}` : `Tướng ở vị trí ${ROLE[filters.role]}`}</h2></div></div>
        <div className="rank-result-controls"><label>Số trận tối thiểu<select aria-label="Số trận tối thiểu Rank" value={filters.min_games} disabled={!catalog || catalog.status === 'no_data'} onChange={event => change('min_games', Number(event.target.value))}>{[1,5,10,20,50].map(value => <option key={value} value={value}>{value} trận</option>)}</select></label><label>Sắp xếp giảm dần<select aria-label="Sắp xếp Rank" value={filters.sort} disabled={!catalog || catalog.status === 'no_data'} onChange={event => change('sort', event.target.value as RankFilters['sort'])}><option value="games">Số trận</option><option value="winrate">Winrate cả trận</option><option value="win_ci95_low">Cận dưới tỷ lệ thắng (Wilson 95%)</option><option value="gold_diff_15_mean">Chênh vàng phút 15</option></select></label></div>
        {filters.sort === 'win_ci95_low' && <p className="micro">Xếp theo đầu thấp của khoảng 95% ở cột WR. Cùng tỷ lệ thắng, mẫu nhiều trận thường có cận dưới cao hơn.</p>}
        {filters.min_games < 5 && <p className="warning">Đang hiện cả kèo ít mẫu. Hãy đọc khoảng tin cậy cùng winrate.</p>}
        {busy && <p className="rank-loading" role="status">Đang đọc thống kê Rank…</p>}
        {result && <>
          <p className="muted rank-result-summary" data-testid="rank-result-summary">Hiển thị {result.returned_rows}/{result.eligible_rows} hàng đạt ngưỡng · {result.scope.games.toLocaleString('vi-VN')} trận trong bộ lọc trước ngưỡng mẫu · Sắp theo {sortedBy}.</p>
          {result.kind === 'role_overview' && <p className="micro">Mỗi hàng gộp những đối thủ tướng đó đã gặp ở vị trí này. Chọn một đối thủ để xem kèo cụ thể.</p>}
          {result.kind === 'directed_matchups' && <p className="micro">Góc nhìn là tướng ở cột trái. Chênh vàng dương nghĩa người chơi tướng đó có nhiều vàng hơn đối diện.</p>}
          {result.rows.length === 0 ? <div className="rank-empty" data-testid="rank-empty"><h2>Chưa có hàng đạt điều kiện</h2><p>Thử đổi tướng, máy chủ hoặc giảm ngưỡng mẫu. {filters.sort === 'gold_diff_15_mean' && 'Xếp theo GD15 cần đủ số đo ở phút 15.'} Thiếu dữ liệu không chứng minh kèo tốt hay xấu.</p>{filters.min_games > 1 && <button onClick={() => change('min_games', 1)}>Hiện cả kèo ít mẫu</button>}</div> : <div className="rank-table-scroll"><table className="rank-table"><thead><tr><th>Tướng / đối thủ</th><th>Trận</th><th>WR cả trận / CI95</th><th>GD15 / số đo</th></tr></thead><tbody>{result.rows.map((row, index) => <tr key={key(row)} className={selected && key(selected) === key(row) ? 'selected' : ''} data-testid={`rank-row-${index}`}><td><button className="rank-row-choice" aria-pressed={!!selected && key(selected) === key(row)} onClick={() => setSelected(row)}><MatchupIcons row={row} images={images} /><span><strong>{row.champion}</strong><small>{row.opponent ? `vs ${row.opponent}` : 'Gộp các đối thủ'}</small></span></button></td><td>{row.games}{row.games < 5 && <small className="rank-sparse">Ít mẫu</small>}</td><td><strong>{percent(row.winrate)}</strong><small>{percent(row.ci95_wilson[0])}–{percent(row.ci95_wilson[1])}</small></td><td>{number(row.gold_diff_15_mean)}<small>n={String(row.gold_diff_15_n ?? 0)}</small></td></tr>)}</tbody></table></div>}
          <p className="micro rank-footer">Xuất CSV/JSON lưu các hàng đang hiển thị. JSON kèm bộ lọc và định danh snapshot. Hai hướng cùng kèo dùng chung trận; không cộng chúng thành mẫu độc lập.</p>
        </>}
      </main>
      {selected && !busy && <Details row={selected} images={images} />}
    </div>
    <footer className="page-footer"><span>DRAFTLAB · Rank snapshot</span><span>Winrate lịch sử · Không gộp điểm Pro · Không cần gọi Riot API khi tra cứu</span></footer>
  </div>
}

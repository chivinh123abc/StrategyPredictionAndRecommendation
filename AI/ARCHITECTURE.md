## Hồ sơ đội hình theo danh mục thống nhất · 29/11/2026

`champion_profiles.py` dùng nguồn Data Dragon và bộ chuẩn hóa `ChampionCatalog` chung. Recommender và K-Means dùng cùng năm thuộc tính cơ bản. Model phân cụm có tệp riêng và kiểm chữ ký danh mục cùng danh sách đặc trưng trước suy luận. Bộ đánh giá toàn tướng tách khỏi tái lập protocol lịch sử. [Chi tiết](../reports/champion_scope/REPORT.md).

## Independent descriptive ban evidence and shared quality metrics — 2026-11-28 (ADR-051)

`DraftMetaSnapshot → ban_history_for(snapshot) → BanHistory`: cached only on the dated snapshot, exact patch-game membership, once-per-game counts for total/phase1/phase2. `pool` is independent of pick eligibility; unavailable/protected/observed-role filters never fabricate statistics. API `/draft/view` exposes `ban_pool_evidence` only on contextual ban turns; contextual recommendations/explanations carry `ban_history` (view also annotates legacy ban advice). UI displays a collapsed pool and per-candidate phase history with explicit `affects_ranking=False`. Missing internal trace yields unknown/null outside-pool status. Contextual v5 remains scorer/auto gate. `draft_quality.retrieval_metrics/quality_report` supplies micro/macro/coverage/MRR and groups for general replay, preserving uncovered labels in denominators. Evaluator is outside runtime; no fitted model or new data dependency. [Report](../reports/general_draft_20261128/REPORT.md):108queries/12series, trial overall micro/macro improves but phase2macro gate fails, so ranking not adopted. Existing eight scoring modules match frozen v5 hashes,30pick states retain scores/order.

## Contextual ban standalone evidence tier — 2026-11-28 (ADR-050)

V5 retains v4 raw utilities but ranks an evidence tier first. standalone_ban_evidence checks only roles contributing enemy base loss: depleted supported partners cover at least existing dependency threshold60% and fewer than min_games observations remain with legal counterpart options. A supported contributing flex role rescues a candidate; missing counterpart observations do not. Public ban_evidence explains counts/reason; API and CLI reject auto-finalizing a review-only ban even under pick test override, while manual choices remain possible. User's exact game2prefix/10Fearless locks is now a regression fixture. V4's pair-loss-only test did not cover this failure. Version identity v5; no pick/legacy/Rank/schema/model change. [Evidence](../reports/ban_repro_20261128/REPORT.md).

## Contextual ban joint pair value — 2026-11-27 (ADR-049, lịch sử v4)

V4 preserves recommender base scores, adds one team-level pool of available bot/sup pair options and separates marginal base/pair losses. Both endpoints must be eligible/supported with sufficient bidirectional positive association; pair value uses min base score and min effective lift, top-k fixed capacity. Disables future pair bonus if an endpoint role is already filled, reusing existing composition scoring. API/CLI exposes ban_value_breakdown and partner support, UI explains the arithmetic. Contextual cache now includes first_side. No data/model/pick/legacy/Rank change. Source/output v3 preserved, fresh-planner frozen replay removes cache bias in comparison. [Report](../reports/ban_pair_marginal_20261127/REPORT.md).

## Contextual ban pair availability — 2026-11-27 (ADR-048, lịch sử v3)

`ban_pair_availability.py` allocates bounded positive association shares from existing role/pair counts to unfilled bot/sup partner options. Contextual BanPlanner attenuates pool utility for unavailable partners, caching immutable snapshot evidence separately from state availability. Each hypothetical ban recomputes both pools, including cross-role partner effects, while retaining the pre-ban evidence tier. Pick/legacy scores remain unchanged. Trace exposes base/adjusted pool utilities and partner support; API public advice exposes a compact list, rendered in inspector. Contextual version v3 invalidates stale session identities. No DB/model/schema change. This is an uncalibrated designed policy, not causal synergy. [Formula/evidence/limits](../reports/ban_pair_availability_20261127/REPORT.md).


## AP bot and opening pick context — 2026-11-27 (ADR-047)

`draft_opportunities.py` reads the existing advisor snapshot and actual DraftState schedule; API view includes descriptive `opening_context` for Phase 1 picks, and session identity includes its version. It reports first-pick ownership independently of side color, remaining consecutive picks, historical presence and available role-aware bot/sup pairs. It does not feed candidate ranking or change pair tiers. React supports explicit free-role assignment before a manual pick; bot labels describe a position and allow AP. No DB/model/schema change. See [review and limitations](../reports/ap_bot_priority_20261127/REPORT.md).

## Rank workspace API/UI — 2026-11-27 (ADR-046)

User requested Rank UI. `rank_workspace.py` consumes the shared frozen explanation provider, filters role/champion/opponent/platform/patch/queue/tier and reuses `aggregate`. Role overviews pool original observations; directed rows retain named opponents. Deterministic display sorting by games/winrate/GD15, no new composite score. Rank catalog/query APIs expose public statistics with content identity guard. React switches Pro/Rank, retaining accepted Pro history via localStorage. Rank cancels obsolete requests, disables stale exports, shows sample/CI/missing states and exports visible rows. No DB schema/model/Pro score change. VERIFIED: 205 unit tests, build, 9 browser cases (including the corrected sparse-pair mobile rerun). [Guide](../docs/UI_RANK.md), [evidence](../reports/ui_rank_20261127/REPORT.md).

## Shared session validation and frozen Rank explanation source — 2026-11-27

ADR-045: `api.app.validated_session` pins cutoff and checks Pro DB/configuration plus `MatchupExplanations.source_identity` before view/action/swap/explain. Shared cached explanation provider reads `data/database/ranked_evidence_report.db`; collector retains live DB. Identity includes Rank content SHA-256/catalog SHA-256 and counts; JSON export includes `explanation_sources`. Rank does not alter Pro scores. Column-wise timestamps preserve `max(qualification,ingestion)`, with existing cutoff filtering. New snapshot uses SQLite backup + existing exporter, public coverage summaries and private DB (no new schema/model). See [current-data guide](../docs/HOAN_THIEN_TREN_DU_LIEU_HIEN_CO.md).

## Inspector whole-panel collapse — 2026-11-24

Inspector dùng local `collapsed` state và conditional body mount; header giữ nhỏ gọn, có `aria-expanded` / `aria-controls`. Không đổi API, selection hay model. Chỉ là NV-24 presentation.

## Inspector click-toggle — 2026-11-24

React `selected` state và `inspectorOpen` tách biệt: nút Đóng giữ lựa chọn, bỏ chọn (deselect) xóa lựa chọn, accept reset cả hai. `selected=null` mặc định nên manual confirm yêu cầu bấm chọn thực sự. Auto engine, backend và schema không đổi (NV-24).

## Sidebar responsive fit — 2026-11-24

CSS-only responsive từ `900px`: grid `1fr / 2.7fr / 1fr`, `min-width: 0`, `margin: 0`, `align-items: stretch`. Backend không đổi; minh chứng NV-24 tại `reports/ui_sidebars_fit/`.

## Three-column choice placement — 2026-11-24

CSS-only `>= 1200px`: workspace 3 cột `300px / flex / 300px`, grid areas `recommend | teams | manual`; setup/turn ở trên, explain/timeline ở dưới. Bảng giữa xếp role dọc và drag không đổi. Màn hình hẹp giữ layout dễ đọc. Không đổi phương pháp khoa học/API (NV-24, không thêm ADR mới). Minh chứng: `reports/archive/ui_flanking_choices/`.

## UI placement correction — 2026-11-24

CSS-only: `.teams-grid` `max-width: 1000px`, `justify-self: center`; `.role-slots` xếp dọc, portrait `47px`. CSS Grid xung quanh (setup trên, hai khu chọn song song, giải thích dưới) giữ nguyên. Không đổi API/schema/score (NV-24, cùng tính năng, không ADR khoa học mới). Minh chứng browser layout tại `reports/archive/ui_centered_board/`. Source/backend giữ nguyên như ADR-043.

## Compact UI and assigned lane policy — 2026-11-24

`draft_safety.py`: `role_preferences` / `infer_free_role` dựa trên `snapshot.role_counts`, `annotate_lane_support` kiểm trực tiếp role hiện tại (`enemy_evidence`), `LANE_REVIEW_VERSION = assigned_lane_review_v2`. Pick factory contextual gắn nhãn và sắp xếp theo Wilson lower bound khi lọc cùng role hoặc khi mọi role trống đã lộ đối thủ; blind không được ưu tiên miễn phí; raw current score không đổi. Gate yêu cầu review khi `n < 5`. API trả `role_preferences`, hỗ trợ suy role khi manual `role=null`, identity bổ sung version `manual_role_policy` và `lane_review_policy`. React CSS Grid: setup trên đầu, bảng đội hình, hai khu chọn song song, inspector dưới; native `dataTransfer` chỉ cho phép cùng phe, server `state.swap` validate và lưu. CLI nhiều ván bắt buộc truyền danh sách `first_picks`, bỏ alternating fallback. Không thêm framework, không đổi DB/model.

## Schedule constraint for bot partners / per-game first selection — 2026-11-24

Thêm module nhỏ `pair_reservation.py` (`enemy_bans_before_next_pick`, `reserve_pairs`), tái sử dụng cache `pair_evidence` theo anchor với pool legal bot/sup đầy đủ từ advisor current. Pick factory contextual thu toàn bộ bot/sup → gắn `priority_tier`/evidence → sắp theo wishlist / lớp đủ mẫu / pair priority / score → áp UI role filter / top 5. Legacy default pick factory không bật guard. `BanPlanner` không đổi. `needs_tactical_review` thêm điều kiện thiếu cặp; history/API whitelist/explain lưu metadata. Không chuyển điểm sang xác suất, không thêm opponent model hay search. API identity/config thêm `pair_safety` version.

`Game.first_side` giữ độc lập với màu map; `run_series` nhận `first_picks`, `first_selection_order` kiểm đủ `n` giá trị side; UI yêu cầu chọn rõ trước khi Sang ván, không tự luân phiên. Metadata BO5 lưu `user_configured` và danh sách; nguồn Fearless không dùng để xác nhận luật First Selection. Không thêm service/framework/database. Sổ mục 29 (MR-24/NV-23), ADR-042.

## Contextual v2 / two panels / snapshot binding — 2026-11-24

Không thêm service/framework mới. `BanPlanner.pool_value` dùng `sum(max(score, 0) top k) / k` thay cho trung bình các ứng viên hiện có; backup trống có utility `0`, còn số đo thực tế vẫn giữ `missing`. API `make_view` sao chép Session, chốt ngày UTC khi `as_of` trống, tính fingerprint trên Pro DB / scope / rosters / teams / scoring / ngưỡng / version; lệch trả `409`. `source_fingerprint` LRU(1) gắn với vòng đời server, đối chiếu hash thật mỗi view; DB thay đổi yêu cầu restart cache. UI tách 2 panel đồng hiện (gợi ý và chọn tay) có nút confirm riêng, thanh cấu hình và export; session fingerprint không hash danh sách moves vì cùng cấu hình dùng xuyên các ván. Đổi settings trước lượt đầu sẽ xóa `snapshot_id` để khởi tạo cấu hình mới; test override không đổi ID/score. Đây là NV-22 + sửa MR-13, không phải global BO5/lookahead. Tài liệu UI/BAN và sổ mục 28.

## Local UI adapter — 2026-11-24 (ADR-040)

Browser React/TS → same-origin `/api` FastAPI → tái sử dụng `DraftState` + `DraftAdvisor` + `BanPlanner` → đọc clean Pro/Rank evidence (read-only). Vite compile sang `web/dist`; `uvicorn 127.0.0.1` phục vụ bundle, chỉ mount thư mục `dist` sau các API routes. Không thêm backend service, DB phiên hay huấn luyện lại model. API stateless kiểm toàn bộ history/swaps; tự suy previous-game locks, không nhận board/score do browser gửi. Một `RLock` bảo vệ cache dùng chung; advisor LRU(4) theo `(region, as_of)`. Input/output có kiểu rõ; whitelist advice loại bỏ contextual trace lớn và định danh cá nhân. `localStorage` v1 chỉ lưu input ở browser, export theo thao tác người dùng. Kiến trúc UI là NV-21 ngoài môn, không thêm MR khoa học. Hướng dẫn và giới hạn: `docs/UI_REACT_TYPESCRIPT.md`.

## Pick scoring comparison within existing advisor — 2026-11-24

Thêm bộ chọn `AdvisorPolicy.scoring`: mặc định `current` hoặc chỉ định `simple`. `recommend_picks` giữ nguyên candidate factory, history và meta snapshot; nhánh `simple` trả về trước công thức pair lift và các bonus của `current`. `_simple_rows` tính trung bình frequency / cosine / WR cùng role (có fallback); `_attach_explanations` dùng chung và không làm đổi điểm. Các cấu trúc `MetaSnapshot` cũ vẫn được xây dựng để phục vụ flex, ban và tổng kết sau draft, nên không tuyên bố toàn bộ MR đã bị gỡ. `BanPlanner` không đổi; tuy nhiên điểm đầu vào pick khác nhau có thể làm đổi điểm ban denial.

`compare_pick_scoring.py` tái sử dụng actual states, chronological series split, holdout, metrics, series bootstrap và `diagnostic_score`; cùng pool theo role (có hash), kèm 8 ablation metrics. Không đưa Rank vào score/eval, không tune. Simulator/series CLI thêm `--pick-scoring current|simple`, lưu đủ giải thích và thành phần; báo cáo đủ 100 actions và lý do của 50 picks. Giữ mặc định `current` vì `simple` làm giảm truy hồi trên tập test; 146 tests + integration PASS. Tài liệu `docs/TINH_GIAN_DIEM_RECOMMENDER.md`, sổ mục 26 (MR-23/NV-20). Không thêm framework/model/schema mới.

## Phạm vi course-sized và quota metadata — 2026-11-24

Không thêm module/framework/thuật toán mới. Giữ dòng chảy dữ liệu sạch → SQL/Pandas/EDA → ML/CB → demo draft có giải thích; các nhánh nghiên cứu giữ ngoài luồng bắt buộc. API/Web fullstack không bắt buộc. Các MR runtime hiện có vẫn giữ nhãn đúng MR, chưa đổi công thức hay ban policy. Quy chuẩn phạm vi: `AI_RULES.md`, constitution `1.2.0`, `docs/PHAM_VI_DO_AN_VUA_SUC.md`.

Rank tables/CLI đặt mặc định `target=None`; report v3 bỏ quota số cố định, các trường cũ để `null` để giữ tương thích, `ugg_reference_status=not_loaded`, `parity=False`. Watch nạp lại cùng DB và checkpoint, bỏ tham số 2,000; PID family và log lưu trong manifest. Không đổi schema SQLite hay model; sổ mục 25 (NV-19).

## Matchup evidence decoration và isolated source experiment — 2026-11-24

matchup_evidence.py: cleanPro -> strictsame-rolejoin -> metricdiff -> descriptiveSourceView; rankSQLite coherentreadonlytransaction -> ingestion-awareavailability -> officialidentity -> SourceView. MatchupExplanations cachedtheoadvisor/context, DraftAdvisor attachsauorder/score; simulatorrenderbảng/why, serializedchoicegiữJSON. Pro scopehistorywindow/region, Rankgộpactualsources trướcas_of, khôngpool2domain. Khôngđổibanplanner/weights/model. export_pro tạo reports/pro_matchups; ví dụ reports/pro_rank_explanations.

evaluate_contextual_evidence: privatefreeze -> prospective5+5seriesafterfreeze or explicitretrospectivediagnostic -> sharedTransferAdvisor/replay/pool -> metrics/CI/temporalflag/readiness. LaneRankEvidence chỉsame-rolehistoricalwins, fixedhybridresidual.0futureProseries thì resultNull/readyFalse; diagnostic khôngpromote. Freeze261Rank/30+30queries,138tests+integrationPASS; docPRO_RANK_MATCHUP_EVIDENCE/sổMR-22/NV-18. KhôngruntimeRanksignalactivation.

## Bảng gộp và luân phiên server — 2026-11-24

Bootstrap mới archive League-v4 Solo/Duo lists rồi batch-upsert seeds/snapshots theo membership thật; refresh15min, source_kind league_list_membership. Cache vẫn TTL15min/snapshot>=end, thiếu/cũ/matchmới dùng individual entries. Không coi seed là chứng cứ của cả trận; classify từng người/all10 không đổi. Raw league_lists/platform/tier/timestamp.json và observed_at gốc để kiểm chứng, không hồi tố rank.

rank_matchup_tables.aggregate nhận pooled/target_games, tính lại từ observations khử trùng, giữ queue/tier/role; ALL_OBSERVED gộp patch/server thực có. export_tables thêm pooled WR cao/thấp/GD15 và progress2.000/kèo, report schema v2, provenance/dấu GD15 giữa patch. update_rank_evidence.next_job lưu metadata scheduler:last_platform, luân phiên discovery/pending giữa server để backlog một nơi không chặn nơi khác. Không đổi schema SQLite, policy Master+/24h/15min, mô hình hoặc Pro score. Doc POOLED_MATCHUPS_UGG_STYLE, sổ MR-21/NV-17; mục tiêu2.000 không là reliability gate.

## RankLake updater -> SQLite evidence -> live descriptive tables — 2026-11-24

rank_lake.py quảnlý private data/database/ranked_evidence.db (khôngcanonical), seed/jobs/snapshot/qualification/rawpath/observations/session. update_rank_evidence.py bootstrapC/GM/M -> recentpagedIDs/queue -> detailageguard -> cachedornew10tiers -> qualificationcheckpoint -> timeline -> atomic10observations; BFSnewhighparticipants. Persistcursor/queue, PK/FK, TTL15minđúngtimestamp, lockmộtwriter vàpolicyfingerprint. Mỗiphiêncaprequest/time, --watchrepeatkhônglifetimecap1.000, khôngcài service. rank_matchup_tables.aggregate/export_tables đọcSQLite-> allraw/sparse và3rankedtables táchwholegameWR/GD15, scopegiữriêng, Wilson/tmeanCI/statusn; checkpoint5jobs/~60s/final, atomicJSON/CSV. KhônggọiML hoặcadvisor; Statskhônglàrecommender/countermechanical. Import10mẫucũidempotent, rawarchive data/raw/rank_lake, reports/rank_matchups_live. Nghiệmthu600+2requests/88games/63tests; docCONTINUOUS_RANK_EVIDENCE, sổMR-20/NV-16.

## Bounded campaigns -> coverage -> conditional Rank readiness — 2026-11-24

collect_rank_batches.py gọi collect_rank_snapshots.collect_run tuần tự với cùng RiotClientbudget/rate state; seedoffset/registry, seenaccepted/rejectedIDs, publiccampaignmanifest. rank_coverage.py đọc từngrun/privateevidence -> reclassify -> chọnaccepted sớmnhất/match -> scope/role/champID observations -> distinct-player count/zerouniverse/deficit CSV -> targetscope mới nhất -> temporalplan và readiness. available_at max10snapshot/detailfetch, history phảiend vàavailabletrướcval, không dùngactualmatchdateđểláchfutureselection. Chưađủn5/3người/2champmỗirole thì chưatriểnkhaiRankrecommender/evaluator/UI. RuntimePro khôngimportmodules này; khônggộp vàoSQLite. Artifacts reports/rank_coverage vàcampaigns, doc RANK_BATCHES_COVERAGE_AND_EVALUATION/sổMR-19/NV-15.

## Snapshot collector độc lập — 2026-11-24

collect_rank_snapshots.py: Challenger seed/Match-v5detail -> League-v4entries/bypuuid cho10người -> parse_snapshot -> perrun private cache -> classify_match(policy floor/age/spread) -> publicsummary/matches/report/acceptedIDs vàacceptedobservations cótimeline. DùngRiotClient retry/rate guard vàtypedRiotError; không importvàoadvisor/ML. Cachekey(platform,puuid) trongrun, khôngreusefreshnessqua các run. Configv2snapshot_collection24h/15min. Cohortsnapshotkhôngthayhistoricalgate trongrank_eligibility/evaluate_rank_transfer; không tạo runtimeRank. Outputs reports/rank_snapshot_collection/{runid}, private data/raw/riot_rank_snapshots/{runid}. Xem sổMR-18/NV-14 vàdocs/COLLECTOR_RANK_SNAPSHOTS.md.

## Hai chế độ và cohort gate — 2026-11-24

Config src/config/draft_modes.json tách Rank (planned runtime) và Pro (legacy/contextual hiện có, Rank signalFalse). rank_eligibility.py đọc raw/manifest/private evidence -> kiểm cấu trúc/tiertemporalprovenance -> audit counts/labels không PUUID. evaluate_rank_transfer gọi audit đúng freeze trước RankEvidence/replay, chỉ nhận eligible IDs; thiếu thì exit2, không overwrite metrics. --allow-seed-only-research là explicit reproduction path, không thay classification thành high verified. Không import gate vào live advisor hoặc dựng runtime Rank ngầm; thiết kế luồng Rank phải riêng luật queue, không reuse nguyên20action/Fearless của giải. Xem sổ mục19/MR-17/NV-13 và docs/HAI_CHE_DO_VA_TIEU_CHUAN_RANK_CAO.md.

## Pipeline nghiên cứu Rank transfer — 2026-11-24

`rank_data_contract.py` tải catalog Data Dragon công khai (không token) và chuẩn ID/alias; collector thêm date range/per-seed/ended_at/interval, cache mới riot_matchups_study. `evaluate_rank_transfer.py` nạp raw và Pro sạch -> chuẩn toàn bộ tên -> draft_states -> split series theo thời gian -> freeze trước validation -> RankEvidence đếm cross-role đối thủ trước cutoff/đúngpatch -> TransferAdvisor subclass chỉ override evaluate_enemy_context -> replay3mode cùng pool -> metrics/bootstrap/contract/splits/trace. Hybrid50/50 residual chỉ khi Rank n>=5, thiếu thì Pro nguyên vẹn. Gold/XP/CS không dùng làm draft inputs. Đây là luồng offline riêng, runtime advisor/ban/simulator không import. Outputs reports/rank_transfer_evaluation, không model hoặc DB mới. Xem MR-16/NV-12 và docs/RANK_TRANSFER_PROTOCOL.md.

## Module Rank/Pro độc lập — 2026-11-24

`src/01_data_pipeline/ranked_matchups.py`: Riot GET -> cache/provenance local `data/raw/riot_matchups/` -> strict roles/timestamps -> Rank observations. `load_clean_tables` read-only -> Pro observations. Aggregate riêng từng miền/patch -> ghép cùngpatch không pooling -> `reports/rank_pro_matchups/`. Advisor/ML không import module này. before mặc định không sau mốc; nearest±1000ms chỉ thống kê mô tả, không dùng cho dự báo đúng mốc. Không migration SQLite hoặc gọi init_db crawler cũ. Hướng dẫn `docs/RIOT_RANK_MATCHUPS.md`, sổ MR-15/NV-11.

## Rà soát50pick contextual, chưa sửa điểm chọn — 2026-11-24

VERIFIED AUDIT: user đã đồng ý bước1 trước, nên chỉ tái dựng50state của5draftcontextual và so248alternativecùngrole hợp lệ; khôngthêmsearch/flexhoặcsửapolicy. audit_draft_choices.py bổsungcompositionevidence/playerhistory/slot/sourcehash/scoregap vàdiagnosticablation; review_contextual_picks.py kiểmtra state/pool/score vàxuấtREVIEW/summary. 50score/top1táilậpkhớpphiênđãlưu, đây khônglàqualitylabel. 38/50pickcóđịchlộnhưngthiếumẫuđốidầu;5blind;7cóítmẫuđủngưỡng.3candidateítmẫuván5:Poppy2,Aurora2,Nasus1.100cặpphốihợp:8đủmẫu,59ítmẫu,32chưathấy,1thiếuanchor. Ablationbỏmetađổitop1ở13lượt,composition14,content1,mastery3,matchup3; khôngsuytướngthaythếtốthơnhoặcđếmsốpicksaibằngtổngnày.

Artifacts reports/contextual_pick_audit.json/md, reports/contextual_pick_review/REVIEW.md vàsummary.json. Sourcehash/state/248legalalternatives/savedscorechecksPASS, khôngthayđổiquyếtđịnhđãlưu/model/DB/train. PhươngphápkiểmđộnhạyMRmớighiởsổmục16; nềnChương1/5x, phầnablationngoàimônvớipolicychẩnđoántựthiếtkế. Phạmvihiệnhànhvẫnlegacy/contextual; bướcflex/đa-serieschưalàmtronglượtnày.

## Hiện hành: chỉ legacy và contextual — 2026-11-24

Theo yêu cầu người dùng, đã BỎ lookahead khỏi mã ban và CLI; không chỉ ẩn menu. BanPlanner chỉ còn one-stepcontextual, ContextualBanPolicy(top3pool/owncost). Gỡ response_distribution/evaluate_root/rollout/leaf/predictor dependency và --ban-response-model; --ban-strategy chỉ legacy|contextual, legacygiữmặcđịnh. Contextual dùng pool_impact/contextual_trace, không xuất search_trace/branches/sensitivity. OpponentModelcũ giữ độc lập, không được contextual dùng đểban; không mởrộngchứcnăngkhác.

VERIFIED:57testsPASS;2seriesT1–Gen.GWorldscutoff13/11patchdataset16.20đều5draft/100actions/50uniquePicks,locks0/10/20/30/40, testtop1override. Pick/ban của cảlegacy/contextual giống phiêntrước (đã so cả100lượtmỗiseries); CLIonegame vàseries từchốilookahead(exit2), helpkhôngcònban-response-model. Newoutputs khôngsearchfields. Báocáohiệnhành reports/legacy_contextual_comparison/{COMPARISON.md,comparison.json,checks.json,legacy/,contextual/}; doc docs/BAN_LEGACY_VA_CONTEXTUAL.md. Khôngtrainmodel/đổiDB/raw. Tài liệu vàreportlookaheadcũđánh dấuLỊCHSỬ, khôngxóa artifact/minhchứng; cácmốcbêndướilàlịch sử trướcquyếtđịnhnày.

## Hoàn tất3mục ban ngữ cảnh, rollout phản ứng và đối chiếu5draft — 2026-11-24

VERIFIED: ban_planner.py/BanPlanner có contextual pool loss địch trừ self-denial theo thứ tựpick thật/roster/Fearless; lookahead shortlist6ban,2response ởfirstopponentturn rồigreedyđến3pick mới/max12plies. OpponentModelđãcó dùng inference, khôngfitmới; fallbacksoftmaxcónhãn. Không épdiversity, khôngcasechampion/team. Mặc địnhlegacy đểtáilập; bật --ban-strategy contextual|lookahead, --ban-response-model PATH. Trace lưu mọiroot/branch/leaf/coverage/omittedmass và sensitivitybounds (khôngCIthốngkê), why/REPORTgiảithích theo lượt.

57testsPASS; so3seriesT1–Gen.GWorlds cùngcutoff13/11patchdataset16.20/rosters/lịchfirstpick, testoverrideTrue theoủyquyền. Mỗi5draft100actions50uniquePicks, khóa0/10/20/30/40; 583branchpaths/295rootreplay hợp lệ, sâu tốiđa9<12. Tập6ban đầu:legacy1tập lặp5ván, contextual5,lookahead5; Jaccard1/.471/.145, khôngclaimđadạng=tốthơn. Lookahead~.471s/banmean,p95.787s,max1.371s trênlầnchạy;cócache. 23/50ban kháccontexttop1. Giữ2response chỉphủmean21.1%khốihỗtrợ,min5.8%;48/50sensitivityboundsoverlap. 41/50pickvẫnthiếucontextđủmẫu. Chưaindependentbanqualitybenchmark/counterevaluator/fullflex hoặcfullBO5plannerđểdànhtướng.

Artifacts: reports/archive/ban_strategy_comparison/COMPARISON.md,comparison.json,checks.json và{legacy,contextual,lookahead}/{QUICK_VIEW.md,REPORT.md,series.json,game_1..5.json/log}. Sổkiếnthứcmục14/MR-13/KH-02 cậpnhật; docs/BAN_NGU_CANH_VA_LOOKAHEAD.md. KhôngđổiDB/schema/raw, khôngtrainmodel, khôngcommit/push. Trạngtháidừngtrướcđượcusergiaotiếprõ3mục; phạmvihoànthànhtạibảnrolloutgiớihạnnày.

## Test đủ5draft T1–Gen.G theo yêu cầu — 2026-11-24

VERIFIED: thêm --allow-statistical-auto cho series, defaultFalse không đổi. User yêu cầu test thiếu tin cậy vẫn chọn số1; toàn bộ5ván chạyTrue, không manualreviewstop nhưng vẫn giữreview_required/counterstatus/coverage. Worlds cutoff13/11 patchdataset16.20.100actions/50uniquePicks, locks0/10/20/30/40 vàvalidate_gamePASS; 38pick thiếu đối đầu đủ mẫu có nhãn. Report dùng đúng tên2đội vàBan1..5/Pick1..5mỗiđội kèmturn1..20. reports/archive/t1_geng_bo5_test_20261124/REPORT.md,QUICK_VIEW.md,series.json,checks.json. Khôngtạo tỉsố hoặc chứngminhcounter/tốiưu. Khôngfitmodel/đổiDB hoặcphươngphápthốngkê. Lượt này chỉ mởtestoverride trongdriver vàđánh sốreport; khôngtiếptụcsearch/planner.

## Hoàn tất phạm vi Trundle/các lựa chọn tương tự, dừng phát triển tiếp — 2026-11-24

VERIFIED: enemy_evidence/evaluate_enemy_context xét mọi role địch, giữ n/CI/coverage và trạng thái mechanical_counter:not_evaluated. Audit50pick đúng state vàtop5, không blacklist tên. Actual Trundle ván2lượt20 vẫn topheuristic nhưng coverage0cũng như alternatives; không có căn cứ xác nhận counter/tướng thay thế tối ưu. Mặc định auto khi địch đủ5và pick thiếu mọi đối đầu đủ mẫu sẽ dừng trướcapply, lưu manual_review/completefalse vàCLIexit3; chọn tay được phép, demoonegame có --allow-statistical-auto rõ nghĩa. Exactcase giữ19actions/jungletrống; CLI casePantheon cũng dừng19actions. 51testsPASS, checks reports/archive/tactical_review_checks.json; docs/RA_SOAT_LUA_CHON_THEO_DOI_HINH.md và sổ kiến thức mục11. Seriesdriver dừng khi cầnreview; các5draft trước đó là lịch sử trướcgate, không được gọicounterđãxác nhận.

Theo chỉ đạo mới, DỪNG sau khi hoàn tất phạm vi trên. Trước chỉ đạo dừng đã dựng4120draftstate/206ván/93seriesWorlds và fit OpponentModel CUDA, validation/time-series split train142/val22/holdout42ván; 840query phát triển R5=.3917 so slot=.2202. Cácmodel/dataset/forecastartifact được giữ, đã ghi sổ; không tiếp tục phát triển hoặc retrain sau thu hẹp phạm vi. Predictor mô phỏng hành vi, không là evaluator cơ chế hoặc planner. Opponent/search/BO5 và nguồn cơ chế patch-specific còn backlog. Không sửa rawDB/schema, không commit/push.

## Quy định cập nhật kiến thức bắt buộc trong SpecKit/agent — 2026-11-23

VERIFIED CONFIGURATION: AI/KNOWLEDGE_RULES.md quy định mọi thay đổi kiến thức/phương pháp/chức năng/output phải cập nhật docs/TONG_HOP_KIEN_THUC_VA_MO_RONG_BAO_CAO.md trong cùng đợt: ID, MH/UD/MR/NV, chương/nguồn, hàm/module, công dụng/giả định, artifact/tái lập, trạng thái/minh chứng/giới hạn. No-impact có lý do; không tạo lý thuyết giả hoặc retrain model không đổi. Root AGENTS.md/GEMINI.md và AI/AI_RULES dẫn quy định; constitution thêmVI, version1.1.0. PrincipleV được làm rõ kiểm chứng theo tác động, không ép sửa tài liệu phải tái tạo.pkl.

SpecKit dùng4project overrides spec/plan/tasks/checklist với mapping và task cập nhật kiến thức bắt buộc; analyze giữread-only, checklist giữreviewownership. Đã kiểm tra actual Resolve-TemplateContent chọn đúng4override;70link sổ kiến thức PASS. Checker bền vững: .specify/scripts/powershell/check-knowledge-templates.ps1. Core templates,9Gemini commandprompts và manifest cài đặt giữ nguyên; không ghi policy vào installation metadata. Đây là policy/template enforcement qua agent và review, chưa là CI bảo đảm tự động mọi thay đổi. Không sửa code thuật toán/model/DB; không train hoặc chạy lại suite ML không liên quan.

## Tổng hợp kiến thức và mục tiêu mở rộng BO5 — 2026-11-23

VERIFIED DOCUMENTATION: docs/TONG_HOP_KIEN_THUC_VA_MO_RONG_BAO_CAO.md là file tổng hợp dùng viết báo cáo: MH-01..14 đối chiếu Chương1..6/5x với hàm, chức năng và đầu ra; MR-01..11 ghi rõ các kỹ thuật ngoài nội dung cụ thể của slide; NV-01..05 ghi nghiệp vụ/Fearless/CLI; KH-01..06 ghi mục tiêu opponent modeling/search/để dành tướng/planner BO5 và đầu ra DỰ KIẾN. Giữ hướng người dùng yêu cầu: vận dụng môn học có mở rộng, có tính trước phản ứng và tối ưu phân bổ tướng cả series. Không ghi planner/opponent model như chức năng đã hiện thực: driver hiện tại vẫn greedy từng lượt.

Đã đối chiếu source, slide text, manifests và artifacts; 65liên kết nội bộ PASS, không link hỏng. Ghi rõ XGBoost CUDA là luồng fit hiện hành; RF/boosting/PCA/K-Means có nền trong bài nhưng import không chứng minh đãfit. Số liệu hiện hành lấy manifest/reports, không trộn mốc cũ. Đây là lượt tài liệu, không đổi thuật toán, DB/model/raw hoặc chạy lại training/benchmark.

## Hiện hành — 5 ván Fearless Worlds (2026-11-23)

VERIFIED: simulate_fearless_series.py chạy đủ5ván Gen.G–Bilibili Gaming, snapshotWLDS as-of2026-11-13 patch dataset16.20 (106ván/94ván patch), cố định Gen.G Blue/BLG Red và luân phiên first-pick B/R/B/R/B theo lịch demo. Không mô phỏng thắng/thua hoặc ép tỉ số2-2; đây là5draft liên tiếp. Fearless khóa mọi tướng PICK trước đó cho cả hai đội, không carry standard bans, không reset ván5. Validator kiểm tra20lượt/5role/5ban mỗi đội và pool dùng trước; 100actions,50uniquePicks, locks[0,10,20,30,40],38testsPASS. Lưu toàn bộ100lượt và căn cứ ở reports/worlds_fearless_bo5/REPORT.md, series.json và game_1..5.json/log.

Pilot min5 dừng ván5 vì pool support không đủ. Tách candidate_min_games khỏi min_games(evidence): series cho ứng viên từ1lần quan sát, giữ evidence5; luôn ưu tiên lớp>=5 trước lớp ít mẫu trong các role đang mở. Chỉ có Yuumi ván5 là sparse_candidate (4trận). Không invent role/tướng hoặc tự giảm ngưỡng tin cậy. Positive log-lift shrink theo weighted_pair/(weighted_pair+10), negative theo weighted_anchor/(weighted_anchor+10), trước geometric aggregation, để chặn bonus lớn từ cặp một-mẫu. Policy có công khai, chưa tối ưu cả series. Default one-game vẫn candidate/evidence5. CLI evaluate WLDS cập nhật audit: Recall@5=.36, Recall@1=.095,MRR5=.184, CI mô tả vsrecent[+.015,+.102625]; benchmark là phát triển nhỏ, chưa đánh giá fullFearless hoặc tăng thắng. Những số liệu36%/MRR.21225 bên dưới thuộc phiên trước shrink bổ sung.

Không đổi DB/schema/raw, tải dữ liệu mới, fit ML hoặc commit/push.

## Hiện hành — phối hợp mọi cặp role, chạy Worlds (2026-11-23)

VERIFIED: DraftMetaSnapshot thống kê đủ 10 cặp role (20 chiều) trên gameid+side, giữ role của cả hai tướng, counts/Wilson cho tần suất ghép cặp và riêng kết quả cả trận. DraftAdvisor dùng conditional co-pick share shrink về marginal, geometric lift qua mọi đồng đội, điều chỉnh odds điểm nền; composition exponent1 là policy công khai chưa học/tune. Synergy WR cũng đã sửa giữ cả hai role. Không có case theo tên tướng, không biến association thành synergy cơ học/tăng thắng. JSON lưu formula/base/lift/evidence và ma trận10cặp/đội; why giải thích công thức.

35 tests PASS, gồm nhiều cặp role, tránh ghép đối thủ, flex role, thiếu mẫu/cutoff, đổi tên tướng không đổi điểm. Hai phiên Gen.G–Bilibili Gaming tại Worlds, Blue/Red first, hoàn thành20lượt/tướng khác nhau; snapshot trước chung kết as-of2026-11-13 patch dataset16.20, 106ván/94ván patch, không dùng4ván final14/11. Lucian–Milio đứng đầu truy vấn support khi đã có Lucian trong hai snapshot LCK/Worlds đã kiểm tra; không ép kết quả hoặc khóa cặp khác.

Audit Worlds200lượt: Recall@5 cũ30%, recent-presence30%, mới36%, MRR@5=0.21225; CI mô tả chênh với baseline[+1,+12]điểm phần trăm. Đây là tập phát triển nhỏ đã xem, chưa phải final test độc lập/đánh giá tăng thắng; chưa tái dựng Fearless series trong benchmark. Candidate coverage86%. Không tải dữ liệu mới, sửa schema/raw DB hoặc huấn luyện ML.

Nguồn hiện hành: docs/WORLDS_ROLE_PAIR_REVIEW.md, reports/archive/worlds_draft_role_pairs.json, reports/archive/worlds_role_pair_checks.json, reports/wlds_draft_policy_evaluation.json; baseline cũ được giữ trong reports/archive/worlds_replay_before_role_pairs.json. LCK và hybrid ghi bên dưới là các mốc lịch sử trước sửa composition.

## Rà soát LCK và meta theo patch — 2026-11-23

VERIFIED: snapshot patch/thời gian chung trong draft_meta.py; presence/slot/player share có decay 21 ngày, cửa sổ 60 ngày; bỏ percentile, giảm cosine, matchup theo phân phối role một-một. Lineup lấy từ trận gần nhất, không là live roster. CLI có as-of/patch/freshness guard/used-champions. Phiên lịch sử bỏ dự báo model để tránh model fit sau cutoff. LCK local đến 2026-09-13, patch dataset16.16, 153 ván cửa sổ/80 ván patch; không có dữ liệu mới được tải. 31 unit tests và 6 CLI scenarios PASS (LCK/LPL/ALL, Red first, previous-game pool, stale-data rejection, missing-patch rejection); checks: reports/archive/lck_meta_checks.json. Replay đóng băng trước 20 trận/200 lượt: Recall@5 policy28.5%, recent-presence27%, long-history24%; CI chênh [-1.5,+4.5] điểm phần trăm, chưa chứng minh ưu thế hoặc tăng thắng. Coverage84.5%, chưa replay đầy đủ Fearless series. Chi tiết docs/LCK_DRAFT_REVIEW.md; reports/lck_draft_policy_evaluation.json. Không sửa raw DB/schema hoặc huấn luyện ML.

## Bản hybrid trước sửa — lịch sử, đã thay policy bên dưới

## Giả lập hybrid ban/pick — 2026-11-23

VERIFIED: giả lập hybrid 20 lượt đã tích hợp historical + content-based/cosine; 24 tests PASS và 5 smoke scenarios hoàn tất 20 tướng khác nhau. Giữ lựa chọn đội/phe, lọc đường, why, chọn tay, swap, wishlist, auto và lưu JSON căn cứ. Pick tối đa điểm weighted rank aggregation; ban theo chênh top1/top2 đối thủ trên bảng hiện tại. Màu phe độc lập thứ tự draft qua --first-pick. Không tuyên bố tối ưu toàn cục/tăng thắng, không đổi benchmark cũ hay huấn luyện model mới. Hướng dẫn: docs/GIA_LAP_BAN_PICK.md; checks: reports/archive/draft_simulator_checks.json.


## Cập nhật Chương 6 — 2026-11-23

VERIFIED: content-based filtering đã có item profile → user profile có trọng số → cosine similarity theo Chương 6. Notebook 02 đã chạy đủ 6 cell mã; 16 regression tests PASS, ba CLI (seed, player, cold-start) và tích hợp engine PASS. Benchmark validation: 299 trận, 2990 truy vấn; Precision@10=0.0494, Recall@5=0.2990; popularity Recall@5=0.4652. Chưa vượt baseline về truy hồi; không tuyên bố tăng thắng. Không huấn luyện lại ML hoặc thay schema/raw DB. Hướng: vận dụng kiến thức môn học, có phần mở rộng. Xem docs/CHUONG_6_CONTENT_BASED.md và reports/content_based_evaluation.md.

> **TRẠNG THÁI ƯU TIÊN — Integrity v2, 2026-11-23.** Dự án đang triển khai theo roadmap; API/web chưa triển khai là công việc kế hoạch. Các tuyên bố cũ bên dưới như “100% Zero-Hardcode”, “hoàn thành 85% về chất lượng”, kết quả model cũ và kết luận nhân quả không còn là trạng thái nghiệm thu. Nguồn hiện hành: [INTEGRITY_V2.md](../docs/INTEGRITY_V2.md), [đánh giá ML](../src/06_machine_learning/evaluation_report.md), [benchmark recommender](../reports/recommender_evaluation.json).

Luồng hiện hành: raw SQLite (read-only) → `src/analysis_data.py` → canonical snapshots/CSV → SQL, EDA, statistics, Draft/Snowball và historical recommender. `validation.py` điều phối partitions, expanding historical encoding, CUDA model selection, calibration, CI và provenance. `evaluate_models.py` dùng test manifest đã lưu; không tạo lại test theo số dòng mới. Rank grouped random do thiếu event time; Pro chronological. REST API/web vẫn Planned.

---

NỘI DUNG LỊCH SỬ / KẾ HOẠCH TRƯỚC INTEGRITY V2:

# SYSTEM ARCHITECTURE (KIẾN TRÚC HỆ THỐNG)

Dự án áp dụng mô hình **Kiến trúc phân tầng hướng dịch vụ (Decoupled / API-First Architecture)** kết nối trực tiếp tầng Khoa học Dữ liệu & Học máy với Giao diện Web App tương tác.

---

## 1. SƠ ĐỒ TỔNG THỂ HỆ THỐNG

```
┌────────────────────────────────────────────────────────────────────────┐
│                        TẦNG 1: DỮ LIỆU & TRÍ TUỆ NHÂN TẠO              │
│       (Data Engineering, Machine Learning & Ban/Pick Recommender)       │
│                                                                        │
│   [Dữ liệu Solo Rank (Riot API)]       [Dữ liệu Esports (Oracle's)]   │
│                 │                                    │                 │
│                 └──────────────┬─────────────────────┘                 │
│                                ▼                                       │
│                [Làm sạch & Chuẩn hóa 1NF / 3NF]                        │
│                                ▼                                       │
│                  [CSDL Quan hệ SQLite (.db)]                           │
│                                │                                       │
│                 ┌──────────────┴──────────────┐                        │
│                 ▼                             ▼                        │
│     [Kiểm định Thống kê & EDA]     [Huấn luyện AI (XGBoost/RF)]        │
│        (Chi-Square, T-Test)          (Acc > 75%, Xuất model .pkl)      │
└────────────────────────────────┬───────────────────────────────────────┘
                                 │
                                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│                         TẦNG 2: CỔNG GIAO TIẾP DỊCH VỤ                 │
│                     (Backend REST API - FastAPI & Uvicorn)             │
│                                                                        │
│   • POST /api/v1/predict      : Dự đoán tỉ lệ thắng (% Winrate)        │
│   • GET  /api/v1/champions    : Danh sách 173 tướng + Stats            │
│   • POST /api/v1/recommend    : Gợi ý cấm/chọn (Ban/Pick AI)           │
│   • GET  /api/v1/analytics    : Số liệu thống kê Meta giải đấu         │
│   • Tự động sinh giao diện kiểm thử Swagger UI (/docs)                 │
└────────────────────────────────┬───────────────────────────────────────┘
                                 │
                                 ▼
┌────────────────────────────────────────────────────────────────────────┐
│               TẦNG 3: GIAO DIỆN WEB APP TƯƠNG TÁC                      │
│          (Web Dashboard / Streamlit - Môn Khoa Học Dữ Liệu)            │
│                                                                        │
│   • Giao diện Web tương tác mô phỏng Cấm/Chọn & Dự đoán 2 giai đoạn    │
│   • Trực quan hóa biểu đồ EDA, Radar Chart 5 trục & Win Condition Card │
│   • Phục vụ báo cáo & demo trực tiếp môn Nhập môn Khoa học Dữ liệu     │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 2. PHÂN TRÁCH NHIỆM TỪNG MODULE (MODULE BOUNDARIES)

### `src/01_data_pipeline/`
- Chịu trách nhiệm: 
  - [`crawl_riot_matches.py`](../src/01_data_pipeline/crawl_riot_matches.py): Gọi Riot Games API (Live Rank VN2, KR), xử lý rate limit HTTP 429 qua Exponential Backoff, trích xuất chỉ số mốc phút thứ 10, chuẩn hóa 1NF & 3NF (Xem [`README_CRAWL_RIOT.md`](../src/01_data_pipeline/README_CRAWL_RIOT.md)).
  - [`sync_google_drive.py`](../src/01_data_pipeline/sync_google_drive.py): Tự động quét và đồng bộ dữ liệu giải đấu từ Google Drive dùng chung; áp dụng Smart Caching manifest và thuật toán regex tự động đón đầu mùa giải mới nhất (2026, 2027...) (Xem [`README_SYNC_DRIVE.md`](../src/01_data_pipeline/README_SYNC_DRIVE.md)).
- Đầu ra: Bảng `matches_10min` trong SQLite `lol_live_data.db`, file CSV `lol_live_ranked_10min.csv` và dữ liệu thô các mùa giải tại `data/raw/*.csv`.

### `src/02_preprocessing/`
- Chịu trách nhiệm: Đọc dữ liệu thô (cả Rank và Esports), lọc bỏ trận Remake/AFK, phát hiện và xử lý giá trị ngoại lai (IQR & Z-score).
- Đầu ra: Dữ liệu sạch đưa vào CSDL và các tập train/test.

### `src/03_database_sql/`
- Chịu trách nhiệm: Quản lý cấu trúc schema CSDL SQLite `lol_live_data.db`, thực thi 5 câu truy vấn SQL phân tích nâng cao (Chương 5, 5x).
- Đầu ra: Các bảng quan hệ và view dữ liệu phân tích.

### `src/04_hypothesis_testing/`
- Chịu trách nhiệm: Thực hiện các phép kiểm định thống kê suy diễn: $Z$-test (Lợi thế Phe Xanh), Two-sample $t$-test (Lăn Cầu Tuyết Đấu giải vs Rank), Chi-Square (Mục tiêu lớn Rồng vs Sâu Hư Không).

### `src/05_visualization/`
- Chịu trách nhiệm: Sinh bộ 5 biểu đồ phân tích EDA độ phân giải cao 300 DPI lưu vào `reports/figures/`.

### `src/06_machine_learning/`
- Chịu trách nhiệm: Huấn luyện mô hình 2 giai đoạn:
  - Tầng 1: Draft Prediction (Phút 0 - cấm chọn).
  - Tầng 2: Snowball Prediction (Phút 10 - kinh tế/mục tiêu).
- Đánh giá: ROC-AUC, Confusion Matrix, Feature Importance.
- Đầu ra: File mô hình `draft_model.pkl`, `snowball_model.pkl`.

### `src/07_recommender/`
- Chịu trách nhiệm: Thuật toán gợi ý tướng khắc chế (Counter Pick) và tương thích đồng đội (Synergy Pick).
- Đầu ra: File `recommender.pkl`.

### `src/api/` (Planned)
- Chịu trách nhiệm: Đóng gói các hàm của tầng ML và Database thành các endpoint RESTful HTTP bằng FastAPI.

### `web/` (Planned)
- Chịu trách nhiệm: Giao diện Web tương tác trình diễn trực tiếp cho giảng viên môn Nhập môn Khoa học Dữ liệu.

---

## 3. TIÊU CHUẨN MÔI TRƯỜNG THỰC THI (RUNTIME ENVIRONMENT STANDARD)

- **Môi trường ảo nội bộ (.venv):** Tọa lạc tại `d:\Chivinh\2026_MonHoc\Nhập môn khoa học dữ liệu\Project\.venv` sử dụng **Python 3.13.14**.
- **Cấu hình IDE:** Tự động nhận diện qua `.vscode/settings.json` (`python.defaultInterpreterPath`).
- **Lệnh kích hoạt nhanh:**
  - PowerShell: `.\.venv\Scripts\Activate.ps1`
  - Command Prompt: `.\.venv\Scripts\activate.bat`
  - Git Bash / Linux: `source .venv/Scripts/activate`
- **Bộ thư viện cốt lõi:** Đã cài đặt hoàn chỉnh `pandas==3.0.6`, `numpy==2.5.3`, `scipy==1.18.1`, `scikit-learn==1.9.1`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `gdown==6.4.0`, `jupyter==1.1.1`.


---

Integrity v2: src/analysis_data.py là chính sách domain cleaning chung; src/06_machine_learning/validation.py quản lý split/manifest/fingerprint/calibration/CI. Pro chia theo thời gian sự kiện; rank grouped random vì CSDL cũ không lưu timestamp trận (không dùng crawled_at làm ngày trận). Schema model v2 bắt buộc retrain.

- 06/12/2026 · Draft Settings lưu plan_side và pick_goals. API xác thực, gắn kế hoạch vào định danh snapshot khi có mục tiêu và chuyển mục tiêu khả dụng vào score_turn theo đúng bên.

- missing_plan_roles tính theo phe, vị trí và tướng khả dụng từ DraftState; score_turn và make_view dùng chung cho gợi ý, Auto và thông báo trên bàn draft.

- Settings.ban_strategy=series dùng lịch sử bản draft theo phe và đếm đúng lượt trên patch; cache phân biệt lịch sử ban trước; khi xem lại ván chỉ dùng các ván kết thúc trước ván được xem.

- Pro Draft 06/12/2026 — Mẫu đối đầu chỉ phân hạng khi bằng điểm trong cùng nhóm ưu tiên. Hiện số thắng/thua, số ván dẫn vàng phút 15 trên số ván đo được và số lần đi cùng đồng đội. Quy tắc áp dụng cho mọi tướng và vị trí. Minh chứng trong reports/lane_sample_review/.

- 06/12/2026. Pro Draft tính thêm số ghép và số ghép kỳ vọng đúng vai trò từ kho CSV cùng mùa trước cửa sổ gần đây. Các trường dẫn xuất ở bộ nhớ, SQLite gốc giữ nguyên. Đã nối API/UI và đối chứng WLDS/ALL. Xem reports/season_pair_trial/ và sổ kiến thức.

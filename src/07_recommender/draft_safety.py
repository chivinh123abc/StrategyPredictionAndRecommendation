"""Observed role frequencies and review of the explicitly assigned lane opponent."""
ROLES=['top','jng','mid','bot','sup']
LANE_REVIEW_VERSION='assigned_lane_review_v4_score_first'
MANUAL_ROLE_VERSION='observed_free_role_v1'


def pick_order_key(row,compare_lanes):
    """Sample coverage only breaks a tie in the underlying unrounded scores."""
    lane=row.get('lane_review',{})
    sparse_lane=bool(compare_lanes and lane.get('opponent') and lane.get('requires_review'))
    sparse_rank=row.get('evidence_status')=='sparse_candidate' and not row.get('archive_supported',False)
    return (not row.get('user_preference'),sparse_rank,
            row.get('pair_reservation',{}).get('priority_tier',1),-row['score'],
            sparse_lane,-row['games'],row['champion'],row['role'])


def role_preferences(snapshot):
    result={}
    for (role,champion),games in snapshot.role_counts.items():
        if role in ROLES and games>0:
            result.setdefault(champion,[]).append({'role':role,'games':int(games)})
    for rows in result.values():rows.sort(key=lambda r:(-r['games'],ROLES.index(r['role'])))
    return result


def infer_free_role(snapshot,champion,occupied):
    for row in role_preferences(snapshot).get(champion,[]):
        if row['role'] not in occupied:return row['role']
    raise ValueError('Không còn vị trí đã được quan sát và đang trống cho tướng này. Hãy kéo đổi đội hình để tạo chỗ hoặc chọn tướng khác.')


def annotate_lane_support(rows,snapshot,enemies,minimum):
    result=[]
    for original in rows:
        row=dict(original);role=row['role'];opponent=enemies.get(role)
        if opponent:
            evidence=snapshot.enemy_evidence(role,row['champion'],role,opponent)
            enough=evidence['games']>=minimum
            info={**evidence,'role':role,'opponent':opponent,'requires_review':not enough,
                'losses':evidence['games']-evidence['wins'],'minimum_games':minimum,
                'status':'observed_lane' if enough else 'insufficient_lane',
                'ranking_confidence_bound':evidence['ci95_wilson'][0],
                'ranking_basis':'score_then_lane_sample_tiebreak_wilson_display_only',
                'version':LANE_REVIEW_VERSION,'assignment_source':'current_draft_role_not_inferred_counter'}
            if not enough:
                info['reason']=(f"Đối thủ cùng vị trí đã lộ: {opponent} ({role}); kèo này có "
                    f"{evidence['games']} mẫu Pro, dưới {minimum}. Không tự chốt dựa vào điểm tổng.")
                row['reasons']=[info['reason'],*row.get('reasons',[])]
        else:
            info={'version':LANE_REVIEW_VERSION,'role':role,'opponent':None,
                  'games':None,'status':'lane_not_revealed','requires_review':False}
        row['lane_review']=info;result.append(row)
    return result

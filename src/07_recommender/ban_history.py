"""Descriptive ban evidence from a dated snapshot, independent of pick eligibility.

Counts are games with an observed ban, not strategic value or win probability.
"""
from collections import Counter

BAN_HISTORY_VERSION='patch_ban_evidence_v1'
EMPTY={'','none','noban','null','nan'}


class BanHistory:
    def __init__(self,snapshot):
        self.patch=getattr(snapshot,'target_patch',None)
        self.roles=getattr(snapshot,'patch_role_counts',{})
        self.counts={key:Counter() for key in ['all','phase1','phase2']}
        self.games=0
        matches=getattr(snapshot,'matches',None)
        if matches is None:return
        patch=matches[matches.gameid.isin(getattr(snapshot,'patch_games',set()))]
        self.games=int(patch.gameid.nunique())
        for _,g in patch.groupby('gameid',sort=False):
            for key,slots in [('all',range(1,6)),('phase1',range(1,4)),('phase2',range(4,6))]:
                columns=[f'ban{i}' for i in slots if f'ban{i}' in g]
                names={v.strip() for v in g[columns].values.ravel() if isinstance(v,str) and v.strip().lower() not in EMPTY}
                self.counts[key].update(names)

    def evidence(self,champion):
        counts={key:int(value[champion]) for key,value in self.counts.items()}
        roles={r:int(n) for (r,c),n in self.roles.items() if c==champion and n>0}
        return {'champion':champion,'version':BAN_HISTORY_VERSION,'patch':self.patch,'games':self.games,
                'ban_games':counts['all'],'phase1_ban_games':counts['phase1'],'phase2_ban_games':counts['phase2'],
                'ban_rate':counts['all']/self.games if self.games else None,'observed_role_games':roles,
                'status':'observed_bans' if counts['all'] else 'no_observed_bans' if self.games else 'no_patch_history',
                'affects_ranking':False}

    def pool(self,unavailable=(),protected=(),min_games=5,target_role=None):
        if not isinstance(min_games,int) or isinstance(min_games,bool) or min_games<1:
            raise ValueError('Ban evidence minimum must be a positive integer')
        blocked=set(unavailable)|set(protected)
        names=[c for c,n in self.counts['all'].items() if n>=min_games and c not in blocked
               and (target_role is None or self.roles.get((target_role,c),0)>0)]
        return [self.evidence(c) for c in sorted(names,key=lambda c:(-self.counts['all'][c],c))]


def ban_history_for(snapshot):
    # One aggregate per dated snapshot; no global cache crossing cutoff/region.
    if not hasattr(snapshot,'_ban_history_evidence'):
        snapshot._ban_history_evidence=BanHistory(snapshot)
    return snapshot._ban_history_evidence

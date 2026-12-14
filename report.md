# Postfiatd consensus-validation safety assessment

Pinned upstream: `postfiatorg/postfiatd`
`0085a1ff885d6a446369cf73a4430f75af22be55`. Permalinks to that commit;
lines verified with `grep -n`. [source]/[modelled] labels; no live
network test was performed.

## Inventory [source]

| Area | Evidence |
|---|---|
| Validation signature verification (verifyDigest over signing hash) | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/libxrpl/protocol/STValidation.cpp#L131-L149 |
| Ledger validated when trusted validations >= quorum | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/consensus/RCLConsensus.cpp#L371 |
| Quorum definition + trusted keys | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/ValidatorList.h#L492-L508 |
| Quorum calculation, publisher-list availability gates achievable quorum | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/ValidatorList.cpp#L1845-L1880 |
| Command-line minimumQuorum override logs "potentially unsafe quorum" | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/detail/ValidatorList.cpp#L1850-L1857 |
| Negative-UNL vote manager, low/high water marks, min local validations | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/misc/NegativeUNLVote.h#L45-L68 |

## Simulator [modelled]

`sim/quorum_sim.py`: quorum = ceil(80% of effective UNL) unless
minimumQuorum override; negative-UNL excluded from effective set.
Cases (`evidence/sim.log`): full-quorum validated (30>=28),
below-quorum stall (20<28), negative-UNL exclusion (effective 30,
quorum 24, validated), conflicting validations stall (18/17 split),
minimum-quorum override validates at 3 (unsafe-config demonstration).

## Findings (severity)

1. **HIGH** [source] minimumQuorum command-line override can force
   an arbitrarily low quorum; code itself warns "potentially
   unsafe" (ValidatorList.cpp#L1850). Any deployment using it
   outside genesis/testing breaks the safety argument.
2. **MEDIUM** [source] Quorum depends on publisher-list availability
   (ValidatorList.cpp#L1859): unavailable publishers can disable
   achievable quorum — liveness depends on list infrastructure.
3. **MEDIUM** [modelled] Conflicting validations split below quorum
   on both hashes: safety holds (no fork validated) but liveness
   stalls until validators converge.
4. **MEDIUM** [source] Negative-UNL exclusion shrinks effective UNL
   and thus quorum; mass exclusion during an incident lowers the
   bar exactly when scrutiny should rise.
5. **LOW** [source] Validation trust rests on signing-key lists;
   key compromise of >20% of UNL breaks quorum safety — rotation
   and manifest handling are the mitigation surface.

## Remediation

Alert if minimumQuorum is set in production config; monitor
publisher-list availability and validation_quorum (exposed in
server info, ValidatorList.cpp#L1649); alert on negative-UNL growth
and conflicting-validation splits; rehearse validator key rotation.

Claim-to-evidence: inventory → permalinks; simulator → sim.log case
lines; digests → evidence/SHA256SUMS (report/scripts/logs).

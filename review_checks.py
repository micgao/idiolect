"""Read-only sensitivity checks for REVIEW.md. Stdlib only, no transcript output.

python3 review_checks.py             # committed JSON only
python3 review_checks.py --corpus    # also needs the original private snapshots
"""

import argparse
import hashlib
import json
import random
import statistics as stats
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import analyze_idiolect as study

P5, P6, PR = 'p_era5_glm53f_clean', 'p_era6_qwen38', 'p_return_glm53f_all'
SG, A1, A2 = 's_all_glm53f', 's_desk_glm53f', 's_desk_glm53f_return'
PRE, B1, B2 = 's_desk_qwen38_all_preexp', 's_desk_qwen38_clean_preexp', 's_desk_qwen38_postexp'
CHANNELS = ('outward', 'thinking')
METRICS = ('cosine_centroid', 'burrows_centroid')
# Each arm is a tuple of strata. As in the study, construct windows before pooling arms.
EXPERIMENTS = {
    '1a': (((P5,), (P6,)), ((SG,), (PRE,))),
    '1b': (((SG,), (PRE,)), ((P5,), (P6,))),
    '5a': (((P5,), (P6,)), ((A2,), (B2,))),
    '5b': (((SG,), (PRE,)), ((A2,), (B2,))),
    '5f': (((P5,), (SG,)), ((PR,), (A2,))),
    '5g': (((P5,), (SG,)), ((P6,), (PRE, B2))),
}
VARIANTS = {
    '5g-B1+B2': (((P5,), (SG,)), ((P6,), (B1, B2))),
    '5g-desktop-only': (((P5,), (A1,)), ((P6,), (PRE, B2))),
    'reverse-to-pre': (((P6,), (PRE, B2)), ((P5,), (SG,))),
    'reverse-to-return': (((P6,), (PRE, B2)), ((PR,), (A2,))),
}


def published(data, experiment, ch):
    return next(v for k, v in data['blind_classification'].items()
                if k.startswith('exp' + experiment + '_') and k.endswith('_' + ch)
                and 'juniper' not in k and 'no_conv_overlap' not in k)


def summary(data):
    print('Reported window balanced accuracy: outward vs thinking (cosine, Burrows)')
    for name in EXPERIMENTS:
        print(name, *[[published(data, name, ch)[m]['balanced_accuracy'] for m in METRICS]
                      for ch in CHANNELS])
    print('Pooled thinking D/E and after removing need(s)/have/has to + maybe (rounded inputs)')
    for key in (P5, P6, PR, A1, B1, B2, A2):
        sens = data['strata'][key + '_thinking']['modality_sensitivity']
        base, drivers = sens['v0_orig'], sens['lexical_drivers_per_1k']
        d = base['deontic'] - drivers['deontic']['need_have_to']
        e = base['epistemic'] - drivers['epistemic']['maybe']
        print(key, base['ratio'], round(d / e, 3))
    print('Puck–Slork outward Burrows distance')
    delta = data['stylometry_disjoint_ge15k']['burrows_delta']
    for p, s in [(P5, A1), ('p_qwen38_xhigh', B2), ('p_era7b_glm53f_return1', A2),
                 ('p_era9_glm53f_return2', A2)]:
        print(p, s, delta[p + '_outward'][s + '_outward'])


def multiplicity(data):
    """Illustration only: Holm adjustment separately for each test, using stored rounded p's."""
    legs = ('p_qwen38_vs_glm53f', 'p_qwen38_vs_return_flash',
            's_desk_qwen_vs_desk_glm', 's_aba_b1_qwen_vs_a2_return')
    endpoints = ('thinking_deo_epi', 'outward_rather_than', 'outward_contr')
    for test in ('permutation_unweighted', 'mann_whitney'):
        family = [(data['conversation_tests'][leg + '_' + ep][test]['p_two_sided'], leg, ep)
                  for leg in legs for ep in endpoints]
        adjusted = 0.0
        print(test, 'raw, Holm (stored 0 means rounded below resolution)')
        for i, (p, leg, ep) in enumerate(sorted(family)):
            adjusted = min(1, max(adjusted, (len(family) - i) * p))
            print(leg, ep, p, round(adjusted, 4))


def predictions(train, test):
    """Recompute binary centroid predictions, retaining per-conversation correctness."""
    columns = list(zip(*(v for arm in train for _, v in arm)))
    mu = list(map(stats.mean, columns))
    sd = [s if s > 1e-9 else 1.0 for s in map(stats.stdev, columns)]

    def z(vec):
        return [(v - m) / s for v, m, s in zip(vec, mu, sd)]

    centers = [[sum(col) / len(arm) for col in zip(*(z(v) for _, v in arm))] for arm in train]
    scores = [defaultdict(list), defaultdict(list)]
    for label, arm in enumerate(test):
        for conv, vec in arm:
            zv = z(vec)
            distances = [study._burrows_and_cosine(zv, c) for c in centers]
            # Study distance order is Burrows, cosine. Resolve ties to class 0.
            predicted = [min(range(2), key=lambda i: distances[i][j]) for j in (1, 0)]
            hits = tuple(int(p == label) for p in predicted)
            scores[label][conv].append(hits)
    return scores


def paired_gap(groups):
    """Percentile diagnostic only: fixed training, resample paired conversations within class."""
    rng = random.Random(42)
    draws = []
    for _ in range(5000):
        draws.append(sum(sum(rng.choices(g, k=len(g))) / len(g) for g in groups) / 2)
    draws.sort()
    return [round(100 * draws[i], 1) for i in (125, 4875)]


def matched_classification(data, strata, words, verify):
    @lru_cache(None)
    def windows(key, ch):
        return [((key[0], row['conv']), row['vec'])
                for row in study._build_conv_windows(strata[key + '_' + ch], words)]

    def arms(spec, ch):
        return [[row for key in arm for row in windows(key, ch)] for arm in spec]

    print('Matched test: #conversations by class; outward %, thinking %, gap pp, paired 95% range')
    print('Metric order: cosine; Burrows')
    for name, (training, testing) in (EXPERIMENTS | VARIANTS).items():
        seen = set()
        scores = []
        for ch in CHANNELS:
            train = arms(training, ch)
            seen.update(c for arm in train for c, _ in arm)
            result = predictions(train, arms(testing, ch))
            if verify and name in EXPERIMENTS:
                for j, metric in enumerate(METRICS):
                    expected = published(data, name, ch)[metric]['confusion']
                    for arm, (label, row) in zip(result, expected.items()):
                        hits = [w[j] for ws in arm.values() for w in ws]
                        assert (len(hits), sum(hits)) == (sum(row.values()), row[label]), (name, ch)
            scores.append(result)
        shared = [sorted((set(o) & set(t)) - seen) for o, t in zip(*scores)]
        assert all(shared) and set(shared[0]).isdisjoint(shared[1]), name
        print(name, list(map(len, shared)), end=' ')
        for j in range(2):
            rates = [[[stats.mean(hit[j] for hit in arm[c]) for c in ids]
                      for arm, ids in zip(result, shared)] for result in scores]
            out, think = [100 * stats.mean(map(stats.mean, channel)) for channel in rates]
            gaps = [[x - y for x, y in zip(a, b)] for a, b in zip(*rates)]
            print(f'{out:.1f} {think:.1f} {out-think:+.1f}', paired_gap(gaps), end='; ')
        print()


def markers(item):
    text, _ = study.clean_prose(study.strip_frontmatter(item['text']))
    tokens = Counter(study.RE_WORD.findall(text.lower()))
    phrases = len(study.RE_DEONTIC_PHRASE.findall(text))
    return Counter(words=tokens.total(), rt=len(study.RE_RATHER_THAN.findall(text)),
                   d=sum(tokens[w] for w in study.DEONTIC_SINGLE) + phrases,
                   e=sum(tokens[w] for w in study.EPISTEMIC_WORDS),
                   phrases=phrases, maybe=tokens['maybe'])


def calendar_check(strata):
    print('Pi GLM during desktop A1 and B1, then B1-only CLI: entries, conversations, words, D/E, RT/1k')
    for ch in CHANNELS:
        pi = strata['s_pi_glm53f_concurrent_' + ch]
        groups = {
            'Pi-A1': [i for i in pi if '2026-11-28T19:37' <= i['ts'] < '2026-11-30T23:38'],
            'Pi-B1': [i for i in pi if '2026-12-01T03:24' <= i['ts'] < '2026-12-02T06:54'
                      and not '2026-12-02T01:35:59Z' <= i['ts'] <= '2026-12-02T04:39:15Z'],
            'CLI-B1': [i for i in strata[B1 + '_' + ch] if i['genre'] == 'cli'],
        }
        for group, items in groups.items():
            s = sum(map(markers, items), Counter())
            print(group, ch, len(items), len({i['conv'] for i in items}), s['words'],
                  round(s['d']/s['e'], 4), round(1000*s['rt']/s['words'], 4))


def row_flags():
    """Recover tool and channel presence, which text-only items do not retain."""
    flags = {}
    for resident, root in [('p', study.PUCK_BACKEND), ('s', study.SLORK_ROOT / 'lifetime-transcripts')]:
        for path in root.glob('*/messages.jsonl'):
            with path.open(encoding='utf-8') as f:
                for line in f:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    msg = row.get('message') or {}
                    if row.get('type') != 'message' or msg.get('role') != 'assistant':
                        continue
                    # Timestamps alone can collide within a thread. Match part type and text too.
                    has_tool = any(p['type'] == 'toolCall' for p in msg['content'])
                    parts = []
                    for part in msg['content']:
                        if part['type'] not in ('text', 'thinking'):
                            continue
                        ch = 'outward' if part['type'] == 'text' else 'thinking'
                        text = part.get(part['type']) or part.get('text') or ''
                        if text.strip():
                            parts.append((ch, hashlib.sha256(text.encode()).digest()))
                    paired = len({ch for ch, _ in parts}) == 2
                    for ch, digest in parts:
                        key = (resident, path.parent.name, row['timestamp'], ch, digest)
                        flags.setdefault(key, set()).add((has_tool, paired))
    return flags


def conversation_checks(strata):
    flags = row_flags()
    subsets = defaultdict(Counter)

    @lru_cache(None)
    def counts(key, ch):
        by_id = defaultdict(Counter)
        for it in strata[key + '_' + ch]:
            row = markers(it)
            by_id[it['conv']].update(row)
            digest = hashlib.sha256(it['text'].encode()).digest()
            # Require a unique flag combination for each join.
            ((has_tool, paired),) = flags[key[0], it['conv'], it['ts'], ch, digest]
            subsets[key, ch, 'tool' if has_tool else 'no-tool'].update(row)
            if paired:
                subsets[key, ch, 'paired'].update(row)
        return by_id

    print('D/E, no drivers, ratio range after dropping any one conversation, zero-E conversations')
    for key in (P5, P6, PR, A1, B1, B2, A2):
        rows = counts(key, 'thinking').values()
        s = sum(rows, Counter())
        loo = [(s['d'] - r['d']) / (s['e'] - r['e']) for r in rows]
        print(key, round(s['d'] / s['e'], 4), round((s['d'] - s['phrases']) / (s['e'] - s['maybe']), 4),
              round(min(loo), 3), round(max(loo), 3), sum(r['e'] == 0 for r in rows))
    print('Shared eligible IDs, then n, MWU p and unweighted permutation p after removing shared IDs')
    for a, b in [(P6, P5), (P6, PR), (PR, P5), (B1, A1), (B1, A2),
                 ('s_desk_qwen38_all_xhigh', A2), ('p_era8_glm54_low', PR)]:
        for ch in CHANNELS:
            cutoff = 1000 if ch == 'thinking' else 500
            if a == 'p_era8_glm54_low':
                cutoff = 500 if ch == 'thinking' else 200
            rates = []
            for k in (a, b):
                rates.append({c: r['d']/r['e'] if ch == 'thinking' else 1000*r['rt']/r['words']
                              for c, r in sorted(counts(k, ch).items())
                              if r['words'] >= cutoff and (ch == 'outward' or r['e'])})
            overlap = rates[0].keys() & rates[1].keys()
            arms = [[v for c, v in arm.items() if c not in overlap] for arm in rates]
            print(a, b, ch, len(overlap), list(map(len, arms)),
                  study.mann_whitney_u_test(*arms)['p_two_sided'],
                  study.conv_permutation_test(*arms)['p_two_sided'])
    print('Row subset: thinking words, D, E, D/E; outward words, RT, RT/1k')
    for key in (P5, P6, PR, A1, B1, B2, A2):
        for ch in CHANNELS:
            counts(key, ch)
        for flag in ('tool', 'no-tool', 'paired'):
            o, t = (subsets[key, ch, flag] for ch in CHANNELS)
            print(key, flag, t['words'], t['d'], t['e'], round(t['d']/t['e'], 4),
                  o['words'], o['rt'], round(1000*o['rt']/o['words'], 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    data = json.loads((root / 'analysis_results.json').read_text())
    summary(data)
    multiplicity(data)
    if args.corpus:
        strata, _, _, audit = study.load_all_corpora()
        if audit['input_file_sha256'] != data['metadata']['input_file_sha256']:
            raise ValueError('Corpus manifest differs from published run')
        calendar_check(strata)
        conversation_checks(strata)
        print('Study features')
        matched_classification(data, strata, data['metadata']['function_words_100'], True)
        print('All candidate function words:', len(study.FUNCTION_WORD_POOL))
        matched_classification(data, strata, sorted(study.FUNCTION_WORD_POOL), False)


if __name__ == '__main__':
    main()

"""D2 self-check: caption years and % signs, and the new build checks.   python tools/render-from-plan/test_d2_checks.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import qa_checks as Q  # noqa: E402
import render_from_plan as R  # noqa: E402

years = R.script_years(['By May 2001, Acme had 2000 crore in cash.', 'Back in 1998 it hired 1,998 people.'])
assert years == {'2001', '1998'}, years
tok = lambda ws: [t[0] for t in R.caption_tokens([(w, i, i + 0.1) for i, w in enumerate(ws)], years=years)]
assert tok(['By', 'May', '2', ',001.']) == ['By', 'May', '2001.']
assert tok(['Almost', '99', '%', 'of']) == ['Almost', '99%', 'of']
assert tok(['hit', '6', 'rupees', '30', 'on']) == ['hit', '₹6.30', 'on'] and tok(['hit', '6', 'Rs', '30,']) == ['hit', '₹6.30,']
assert tok(['at', 'Rs', '.58', 'per']) == ['at', '₹58', 'per']
assert not any(b for *_, b in R.caption_tokens([('every', 0, .2), ('at', .4, .6), ('6.', .6, .9)], breaks=[1.2]))   # R2: no break before the last word
assert tok(['at', '544', 'Rs,', 'then']) == ['at', '₹544,', 'then']   # R2: Whisper's '544 Rs' (spoken 'rupees')
caps = [x for _, _, x in R.caption_phrases([('vanished', 35.2, 35.4), ('in', 35.45, 35.6), ('days.', 35.7, 35.9), ('Acme', 35.5, 36.3), ('sat', 36.3, 36.5)], breaks=[35.5])]
assert caps == ['vanished in days.', 'Acme sat'], caps
assert [x for _, _, x in R.caption_phrases([('official', 0, 0.3), ('C.', 0.3, 0.5), ('Achuthan', 0.5, 0.9), ('joined.', 0.9, 1.2)])] == ['official C. Achuthan joined.']
assert [x for _, _, x in R.caption_phrases([('interim', 0, 0.3), ('CEO', 0.3, 0.6), ('A.S.', 0.6, 0.9), ('Murty', 0.9, 1.2), ('joined.', 1.2, 1.5)], max_chars=16)][:2] == ['interim CEO', 'A.S. Murty']   # an initial goes on with its name
assert Q.caption_lint(['By May 2,001 it was over.'])
assert Q.lost_percent(['Almost 99 of shareholder value'], ['Almost 99% of shareholder value vanished.'])
assert not Q.lost_percent(['Almost 99% of it'], ['Almost 99% of shareholder value vanished.'])
assert len(Q.duplicate_text({'template': 'figure_card', 'params': {'display': '544', 'label': '544'}})) == 2
assert not Q.duplicate_text({'template': 'figure_card', 'params': {'display': '₹544', 'label': 'share price at peak', 'compare': {'text': 'vs ₹6.30 after'}},
                             'overlay': {'title': 'The fall'}})
assert Q.slow_shots({'shots': [{'id': 'a', 'start': 0, 'end': 9, 'template': 'clip', 'params': {}}]})
assert not Q.slow_shots({'shots': [{'id': 'a', 'start': 0, 'end': 9, 'template': 'flow_diagram', 'params': {'nodes': [{'at': 2.5}, {'at': 5}, {'at': 7.5}]}}]})
# R2: nothing starts empty: hook shot complete by 1 s, first element by 0.4 s, Wikipedia never on screen
hook = {'id': 'S2_001', 'template': 'line_ribbon_3d', 'start': 0, 'end': 5, 'params': {'points': [{'at': 0.5}, {'at': 2.0}, {'at': 3.0}], 'lost': {'land': 3.0}}}
Q.nothing_empty(hook, True)
assert [x['at'] for x in hook['params']['points']] == [0.1, 0.67, 1.0] and hook['params']['lost']['land'] == 3.0, hook   # the count keeps its word
assert not Q.empty_at(hook, 0.3, True) and not Q.empty_at(hook, 1.0, True)
card = {'id': 'S1_001', 'template': 'figure_card', 'start': 0, 'end': 5, 'params': {'mode': 'counter', 'value': 7000, 'land': 3.1}}
assert Q.empty_at(card, 0.3, True)
Q.nothing_empty(card, True)
assert card['params'] == {'mode': 'counter', 'value': 7000, 'land': 3.1, 'hook': True} and not Q.empty_at(card, 0.3, True)
flow = {'id': 'S010', 'template': 'flow_diagram', 'start': 0, 'end': 5, 'params': {'nodes': [{'at': 2.2}, {'at': 1.6}]}}
assert Q.empty_at(flow, 0.6, False)
Q.nothing_empty(flow, False)
assert [n['at'] for n in flow['params']['nodes']] == [2.2, 0.4] and not Q.empty_at(flow, 0.6, False)
vs = {'id': 'S011', 'template': 'versus_split', 'start': 0, 'end': 5, 'params': {'left': {'land': 1.5}, 'right': {'land': 3}}}
Q.nothing_empty(vs, False)
assert vs['params']['left']['land'] == 0.4
line = {'id': 'S2_033', 'template': 'line_ribbon_3d', 'start': 0, 'end': 6, 'params': {'points': [{'at': 1.5}, {'at': 3.0}, {'at': 4.0}]}}
Q.nothing_empty(line, False)
assert [x['at'] for x in line['params']['points']] == [0.4, 0.9, 4.0]
assert Q.unsourced_text({'template': 'document_3d', 'params': {'caption': 'Illustrative reconstruction · source: Wikipedia: Acme scandal'}})
assert Q.unsourced_text({'template': 'flow_diagram', 'params': {'nodes': [{'sub': 'as reported'}]}})
assert not Q.unsourced_text({'template': 'flow_diagram', 'params': {'nodes': [{'sub': 'as reported by The Hindu, 9 Jan 2009'}], 'bg_image': 'x/wikipedia_plate.jpg'}})
print('ok')

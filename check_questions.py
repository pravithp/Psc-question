"""Checks questions.json: format, unique ids, no repeated questions, valid answer index."""
import json
import re
import sys


def norm(s):
    return re.sub(r"[\s\?\.\!\,\:\;\(\)'\"]+", "", s).lower()


def main():
    data = json.load(open("questions.json", encoding="utf-8"))
    errors = []
    if not isinstance(data, list) or not data:
        sys.exit("questions.json must be a non-empty list")
    ids, texts = {}, {}
    for pos, q in enumerate(data, 1):
        tag = f"#{pos} (id {q.get('id')})"
        for key in ("id", "category", "question", "options", "answer"):
            if key not in q:
                errors.append(f"{tag}: missing '{key}'")
        if errors and errors[-1].startswith(tag):
            continue
        if q["id"] in ids:
            errors.append(f"{tag}: id repeats #{ids[q['id']]}")
        ids[q["id"]] = pos
        for key in ("category", "question"):
            if not isinstance(q[key], str) or not q[key].strip():
                errors.append(f"{tag}: '{key}' is empty")
        opts = q["options"]
        if not isinstance(opts, list) or len(opts) != 4:
            errors.append(f"{tag}: needs exactly 4 options")
        else:
            if any(not isinstance(o, str) or not o.strip() for o in opts):
                errors.append(f"{tag}: an option is empty")
            if len({norm(str(o)) for o in opts}) != len(opts):
                errors.append(f"{tag}: two options are the same")
        if not isinstance(q["answer"], int) or not (0 <= q["answer"] < len(opts if isinstance(opts, list) else [])):
            errors.append(f"{tag}: 'answer' must be the index (0-3) of the correct option")
        key = norm(str(q["question"])) + "|" + "|".join(sorted(norm(str(o)) for o in q["options"]))
        if key in texts:
            errors.append(f"{tag}: same question as #{texts[key]}")
        texts[key] = pos
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} problem(s) found")
    print(f"OK: {len(data)} questions")


main()

# --- facts.json check ---
import os as _os
if _os.path.exists('facts.json'):
    import json as _j
    _f=_j.load(open('facts.json',encoding='utf-8'));_ids=set()
    for _x in _f:
        assert _x['id'] not in _ids,'duplicate fact id %s'%_x['id'];_ids.add(_x['id'])
        assert _x['text'].strip() and _x['tag'].strip(),'empty fact %s'%_x['id']
    assert len({x['text'] for x in _f})==len(_f),'repeated fact'
    print('OK: %d facts'%len(_f))

# --- notes.json check ---
if _os.path.exists('notes.json'):
    _n=_j.load(open('notes.json',encoding='utf-8'))
    assert isinstance(_n,dict) and _n,'notes.json must be a non-empty object'
    for _k,_v in _n.items():
        assert isinstance(_v,list) and _v,'notes %s empty'%_k
        for _s in _v:
            assert _s['t'].strip() and isinstance(_s['p'],list) and _s['p'] and all(x.strip() for x in _s['p']),'bad section in %s'%_k
    print('OK: %d note topics'%len(_n))

# --- lessons.json check ---
if _os.path.exists('lessons.json'):
    _l=_j.load(open('lessons.json',encoding='utf-8'))
    assert isinstance(_l,dict) and _l,'lessons.json must be a non-empty object'
    for _k,_v in _l.items():
        assert isinstance(_v,list) and len(_v)==6,'lessons %s needs 6 days'%_k
        for _d in _v:
            assert _d['t'].strip() and isinstance(_d['p'],list) and len(_d['p'])>=5 and all(x.strip() for x in _d['p']),'bad lesson in %s'%_k
    _q=_j.load(open('questions.json',encoding='utf-8'))
    for _x in _q:
        if 'topic' in _x:
            _kk,_dd=_x['topic'].rsplit('-',1)
            assert _kk in _l and _dd in '123456','bad topic %s'%_x['topic']
    print('OK: %d lesson topics'%len(_l))

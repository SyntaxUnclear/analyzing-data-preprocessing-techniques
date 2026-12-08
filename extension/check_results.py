"""Offline checks for the stored experiment evidence (no third-party packages)."""
import csv
import json
import math
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def read(name):
    return json.loads((ROOT / name).read_text())

def close(a, b):
    assert math.isclose(float(a), float(b), rel_tol=1e-10, abs_tol=1e-12), (a, b)

with (ROOT / 'metrics.csv').open(newline='') as f:
    rows = {(r['dataset'], r['model']): r for r in csv.DictReader(f)}
assert len(rows) == 4
for stem, file_count, raw_rows, test_count, manifest in [
    ('primary', 8, 18562468, 22124, 'uwf_urls_2022_primary.txt'),
    ('fall', 13, 700340, 25039, 'uwf_urls_2022_fall.txt')
]:
    main = read(stem + '_results.json')
    repeat = read('verification/' + stem + '.json')
    assert main['raw_rows'] == raw_rows == sum(f['rows'] for f in main['files'])
    urls = (ROOT / manifest).read_text().splitlines()
    assert len(urls) == file_count == len(main['files'])
    assert urls == [f['url'] for f in main['files']]
    for file in main['files']:
        assert file['bytes'] > 0 and len(file['sha256']) == 64
        int(file['sha256'], 16)
    assert main['sample_counts']['train'] == {'none': 10000}
    assert main['sample_counts']['validation'] == {'none': 5000}
    assert sum(main['sample_counts']['test'].values()) == test_count
    dates = {name: [datetime.fromisoformat(x) for x in values] for name, values in main['dates'].items()}
    assert dates['train'][1] < dates['validation'][0]
    assert dates['validation'][1] < min(dates['test_benign'][0], dates['test_attack'][0])
    assert main['seed'] == repeat['seed'] == 42
    for name, model in main['models'].items():
        row = rows[main['dataset'], name]
        tn, fp, fn, tp = (model[x] for x in ('tn', 'fp', 'fn', 'tp'))
        assert tn + fp + fn + tp == test_count
        assert tn + fp == main['sample_counts']['test']['none']
        close(tp / (tp + fn), model['recall'])
        close(fp / (fp + tn), model['fpr'])
        close((tp + tn) / test_count, model['accuracy'])
        for key in ('accuracy', 'precision', 'recall', 'f1', 'fpr', 'auroc', 'average_precision',
                    'tn', 'fp', 'fn', 'tp', 'validation_fpr', 'threshold'):
            close(row[key], model[key])
            close(repeat['models'][name][key], model[key])
        print(f"{main['dataset']} {name}: recall {model['recall']:.2%}, FPR {model['fpr']:.2%}, AUROC {model['auroc']:.2%}")

main = read('fall_results.json')
diagnostic = read('verification/fall_original_diagnostics.json')
sensitivity = read('verification/fall_multilabel_sensitivity.json')
assert sensitivity['retain_multilabel'] and not diagnostic['retain_multilabel']
for name, model in main['models'].items():
    for field in ('recall', 'fpr', 'auroc', 'threshold'):
        close(diagnostic['models'][name][field], model[field])
    new = sensitivity['models'][name]
    close(new['threshold'], model['threshold'])
    assert new['tn'] == model['tn'] and new['fp'] == model['fp']
    assert new['tp'] + new['fn'] == model['tp'] + model['fn'] + 2931
    assert new['recall'] < .01
    print(f"Fall22 sensitivity, {name}: {new['tp']}/{new['tp'] + new['fn']} attacks caught")
print("PASS: saved metric, manifest, split, repeatability and sensitivity checks.")

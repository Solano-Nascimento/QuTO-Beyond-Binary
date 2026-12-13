"""One-shot dispatch and independent retrieval. No automatic execution or retries."""
import json
import os
import time
from dataclasses import asdict

import numpy as np
from qiskit.providers import JobStatus

from src.ghz5_live_preflight import (ROOT, OUTPUT, LOCK, SHOTS, check_default,
                                     compare, digest, prepare, require)

ARCHIVE = ROOT/'results/raw/ghz/ghz5_lagrange_tomography_512'
REPORT = ROOT/'results/processed/ghz/tomography_512'


def save(path, data):
    with path.open('x') as file:
        json.dump(data, file, indent=2)
        file.flush()
        os.fsync(file.fileno())


def submit_once(backend, *, seconds, active_shots, project_verified=False,
                no_duplicate=False, authorized=False, archive=None):
    archive = ARCHIVE if archive is None else archive
    require(authorized and project_verified and no_duplicate, 'dashboard or authorization')
    require(seconds >= 60 and 0 <= active_shots <= 2500000-124416, 'resources')
    require(OUTPUT.exists(), 'manifest absent')
    definition, manifest = prepare(backend)
    require(definition.shots == 512 and len(definition.circuits) == 243, 'allocation')
    check_default(backend)
    # Exclusive durable intent. Any ambiguous error leaves the directory in place.
    archive.mkdir(exist_ok=False)
    save(archive/'intent.json', dict(manifest_sha256=digest(manifest),
                                    circuits=[asdict(c) for c in definition.circuits]))
    tracker = backend.client.submit_circuit_job(definition)
    save(archive/'job.json', dict(job_id=str(tracker.job_id)))
    return str(tracker.job_id)


def collect(backend, *, archive=None):
    archive = ARCHIVE if archive is None else archive
    uid = json.loads((archive/'job.json').read_text())['job_id']
    job = backend.retrieve_job(uid)
    while True:
        check_default(backend)
        status = job.status()
        if status == JobStatus.DONE:
            break
        require(status not in (JobStatus.ERROR,JobStatus.CANCELLED), 'job failed')
        time.sleep(10)
    result = job.result()
    data = result.to_dict()
    records = [dict(name=r['header']['name'], calibration=str(r.get('calibration_set_id')),
                    shots=r['shots'], counts=dict(result.get_counts(i)))
               for i,r in enumerate(data['results'])]
    save(archive/'raw.json', dict(job_id=result.job_id, records=records))
    payload = job._job_tracker.payload()
    save(archive/'returned.json', dict(calibration=str(payload.calibration_set_id),
         shots=payload.shots, circuits=[asdict(c) for c in payload.circuits]))
    save(archive/'timeline.json', [dict(status=e.status, timestamp=e.timestamp.isoformat())
                                   for e in job._job_tracker.job_data.timeline])
    check_default(backend)
    if archive == ARCHIVE:
        return analyze_archive()
    return validated_counts(archive)


def validated_counts(archive):
    def read(name):
        return json.loads((archive/name).read_text())
    manifest = json.loads(OUTPUT.read_text())
    raw, payload = read('raw.json'), read('returned.json')
    uid = read('job.json')['job_id']
    require(uid == raw['job_id'] and payload['calibration'] == LOCK
            and payload['shots'] == SHOTS and read('intent.json')['manifest_sha256']
            == digest(manifest), 'provenance')
    counts = {}
    for entry, rec, circ in zip(manifest['batch'], raw['records'], payload['circuits'], strict=True):
        s = entry['setting']
        require(rec['calibration'] == LOCK and rec['name'] == 'T_'+s
                and digest(circ) == entry['sha256'] and rec['shots'] == SHOTS
                and sum(rec['counts'].values()) == SHOTS, 'unmatched result')
        counts[s] = rec['counts']
    return counts


def analyze_archive():
    counts = validated_counts(ARCHIVE)
    stats = compare(counts, LOCK)
    from src.ghz5_tomography import reconstruct
    import matplotlib.pyplot as plt
    REPORT.mkdir(exist_ok=False)
    save(REPORT/'statistics.json',stats)
    fig, axes = plt.subplots(2,2,figsize=(9,8),layout='constrained')
    for axis, name, matrix in zip(axes, ('Linear','Projected'), reconstruct(counts,SHOTS)):
        np.save(REPORT/(name+'.npy'),matrix)
        for ax, label, values in zip(axis, ('real','imaginary'), (matrix.real,matrix.imag)):
            img = ax.imshow(values,cmap='RdBu_r',vmin=-.55,vmax=.55)
            ax.set(title=f'{name} · {label}',xlabel='Column',ylabel='Row')
    fig.colorbar(img,ax=axes)
    fig.savefig(REPORT/'density.png')
    plt.close(fig)
    (REPORT/'report.md').write_text(f"""# LAGRANGE GHZ-5 cross-check

One job `{uid}`, calibration `{LOCK}`, 243 settings × 512 raw shots.
Linear fidelity {stats['linear_F']:.8f}, direct one-sided Hoeffding 95% lower
{stats['lower95']:.8f}. GME threshold exceeded: {stats['certified']}.
PSD projection {stats['projected_F']:.8f} is descriptive and potentially biased.
Matched Z/X witness {stats['witness']:.8f}, union-bound lower {stats['witness_lower95']:.8f}.
Both estimates share data and assume stable preparation and trusted measurement.
No across-run SD or margin. A single check cannot establish ten-run reproducibility or guarantee Level 4.

![Density matrices](density.png)
""")
    return stats

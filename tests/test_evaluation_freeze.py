import json
from pathlib import Path

import pytest

from qa_poc.config import ModelBrowserSettings
from qa_poc.evaluation_freeze import Matrix, Review, check_canary, schedule, seal, verify_job
from qa_poc.experiments import GroundTruth, load, write
from scripts.phase_e_pilot import job_for


def test_freeze_checks_all_pairs_and_rejects_drift(tmp_path):
    matrix = Matrix.model_validate(load(Path("docs/phase-e-matrix.json")))
    rows = schedule(matrix)
    assert len(rows) == 450 and len({row["trial"] for row in rows}) == 450
    assert sum(row["variant"] == "clean" and row["mode"] == "llm" for row in rows) == 75
    repo = tmp_path / "release"
    (repo / "qa_poc").mkdir(parents=True)
    module = repo / "qa_poc" / "example.py"
    module.write_text("x = 1", encoding="utf-8")
    public, private = tmp_path / "runner", tmp_path / "evaluator"
    jobs = public / "jobs"
    jobs.mkdir(parents=True)
    private.mkdir()
    apps = {c.id: target.id for target in matrix.targets for c in target.cases}
    digest = "a" * 64
    review = Review(release="test-fixture", independent_owner="Synthetic metadata for this test",
                    holdout_digest=digest, fixture_digests=dict.fromkeys(apps.values(), digest),
                    reset_protocol=dict.fromkeys(apps.values(), "Restore starting state"),
                    locale="en-US", chromium="fixture", pricing_revision="fixture",
                    private_canary="THIS_TESTS_THE_PRIVATE_CANARY", trials=[
                        dict((k, row[k]) for k in ("trial", "case", "repeat", "variant")) for row in rows])
    oracle = []
    for row in rows:
        seeded = row["variant"] == "seeded"
        job = job_for(row["trial"], row["mode"], "http://localhost:8000", "Show", "Ready", True)
        write(jobs / f'{row["trial"]}.json', job.model_dump(mode="json"))
        oracle.append({"trial": row["trial"], "application": apps[row["case"]], "mode": row["mode"],
                       "variant": row["variant"], "expected": {"visible_result": "FAIL" if seeded else "PASS"},
                       "failure_signatures": {"visible_result": {"observed": "Unavailable"}} if seeded else {}})
    truth = GroundTruth.model_validate({"trials": oracle})
    cfg = ModelBrowserSettings(_env_file=None)
    frozen = seal(matrix, review, truth, public, private, repo, cfg)
    seal_path = public / "seal.json"
    write(seal_path, frozen)
    job_path = next(jobs.glob("*.json"))
    verify_job(seal_path, job_path, repo, cfg)
    with pytest.raises(ValueError, match="configuration"):
        verify_job(seal_path, job_path, repo, cfg.model_copy(update={"max_actions": cfg.max_actions + 1}))
    module.write_text("x = 2", encoding="utf-8")
    with pytest.raises(ValueError, match="Implementation"):
        verify_job(seal_path, job_path, repo, cfg)
    module.write_text("x = 1", encoding="utf-8")
    job_data = load(job_path)
    job_data["seed"] += 1
    write(job_path, job_data)
    with pytest.raises(ValueError, match="reviewed job"):
        verify_job(seal_path, job_path, repo, cfg)
    job_path.unlink()
    with pytest.raises(ValueError, match="trial slots"):
        seal(matrix, review, truth, public, private, repo, cfg)
    (public / "trace.json").write_text(json.dumps(review.private_canary), encoding="utf-8")
    with pytest.raises(ValueError, match="canary"):
        check_canary(public, review.private_canary)

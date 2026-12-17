"""Evaluator-side seal and runner-side verification for a Phase E campaign."""
import argparse
import hashlib
import json
import secrets
import sys
from importlib.metadata import requires, version
from itertools import product
from pathlib import Path

from pydantic import Field

from .browser_workflow import retry_settings
from .config import ModelBrowserSettings
from .experiments import GroundTruth, PublicJob, load, write
from .workflow_contracts import Contract

MODES = ("fixed", "random", "llm")
VARIANTS = ("clean", "seeded")
PACKAGE = "qa-agent-poc"


class Case(Contract):
    id: str = Field(pattern=r"^[a-z][a-z0-9-]+$")
    objective: str
    expected: str


class Target(Contract):
    id: str = Field(pattern=r"^[a-z][a-z0-9-]+$")
    full_stack: bool
    independent: bool = False
    cases: list[Case] = Field(min_length=5, max_length=5)


class Matrix(Contract):
    targets: list[Target] = Field(min_length=5, max_length=5)


class Trial(Contract):
    trial: str
    case: str
    variant: str
    repeat: int = Field(ge=1, le=3)


class Review(Contract):
    release: str
    independent_owner: str = Field(min_length=1)
    holdout_digest: str = Field(pattern="^[a-f0-9]{64}$")
    fixture_digests: dict[str, str]
    reset_protocol: dict[str, str]
    locale: str = Field(min_length=1)
    chromium: str = Field(min_length=1)
    pricing_revision: str = Field(min_length=1)
    private_canary: str = Field(min_length=24)
    trials: list[Trial]


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def hash_file(path):
    return digest_bytes(path.read_bytes())


def code_digest(repo):
    package = repo / "qa_poc"
    sources = [path for path in package.rglob("*")
               if path.is_file() and path.suffix in {".py", ".js", ".css", ".html"}]
    inventory = {path.relative_to(package).as_posix(): hash_file(path) for path in sorted(sources)}
    requirements = sorted(requires(PACKAGE) or [])
    distribution = {name: version(name) for name in (entry.split("==")[0] for entry in requirements)}
    ledger = {"inventory": inventory, "requirements": requirements, "installed": distribution,
              "python": list(sys.version_info[:3])}
    return digest_bytes(json.dumps(ledger, sort_keys=True).encode())


def config_snapshot(cfg):
    return {**retry_settings(cfg), "max_actions": cfg.max_actions, "headless": cfg.browser_headless, "browser_locale": cfg.browser_locale,
            "provider_endpoint_digest": digest_bytes(cfg.llm_base_url.encode())}


def target_cases(matrix):
    ids = {t.id for t in matrix.targets}
    cases = {case.id: t.id for t in matrix.targets for case in t.cases}
    if len(ids) != 5 or len(cases) != 25 or sum(t.full_stack for t in matrix.targets) < 2:
        raise ValueError("Campaign needs five distinct targets, 25 distinct objectives and two full-stack targets")
    if sum(t.independent for t in matrix.targets) != 1:
        raise ValueError("Designate one independent holdout")
    return cases


def schedule(matrix):
    """Create the evaluator-only pairing sheet before jobs or scoring labels are written."""
    return [{"trial": secrets.token_hex(12), "case": case, "variant": variant, "repeat": repeat, "mode": mode}
            for case, variant, repeat, mode in product(target_cases(matrix), VARIANTS, range(1, 4), MODES)]


def separated(public, private):
    public, private = public.resolve(), private.resolve()
    if public.is_relative_to(private) or private.is_relative_to(public):
        raise ValueError("Runner and evaluator packages must be disjoint directory trees")


def check_canary(directory, canary):
    needle = canary.encode()
    for path in directory.rglob("*"):
        if path.is_symlink():
            raise ValueError("Runner package and trace tree cannot contain symbolic links")
        if needle in path.name.encode() or path.is_file() and needle in path.read_bytes():
            raise ValueError("Private evaluator canary appeared in the runner package or artifacts")


def seal(matrix, review, truth, public, private, repo, cfg):
    separated(public, private)
    if cfg.browser_locale != review.locale:
        raise ValueError("Configured browser locale differs from the reviewed locale")
    cases = target_cases(matrix)
    targets = set(cases.values())
    holdout = next(t.id for t in matrix.targets if t.independent)
    if set(review.fixture_digests) != targets or set(review.reset_protocol) != targets:
        raise ValueError("Every target needs a fixture digest and reset protocol")
    if (review.fixture_digests[holdout] != review.holdout_digest
            or any(len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest)
                   for digest in review.fixture_digests.values())
            or not all(text.strip() for text in review.reset_protocol.values())):
        raise ValueError("Fixture version and independent holdout evidence are required")
    jobs_dir = public / "jobs"
    entries = {}
    pairs = {}
    observed = set()
    oracles = {row.trial: row for row in truth.trials}
    metadata = {row.trial: row for row in review.trials}
    for path in sorted(jobs_dir.glob("*.json")):
        job = PublicJob.model_validate(load(path))
        trial = metadata.get(job.trial)
        oracle = oracles.get(job.trial)
        if (not trial or not oracle or path.stem != job.trial or job.trial in entries
                or job.mode != oracle.mode or trial.variant != oracle.variant
                or cases.get(trial.case) != oracle.application):
            raise ValueError("Public job, private schedule and oracle disagree")
        plan = job.launch.plan
        checks = {step.id for step in plan.steps}
        if job.launch.verification:
            checks.update(check.id for check in job.launch.verification.checks)
            if job.launch.verification.source:
                raise ValueError("Keep reviewed source hints in a separate assisted cohort")
        if set(oracle.expected) != checks:
            raise ValueError("Private oracle must cover every reviewed check")
        pair_key = (trial.case, trial.variant, trial.repeat)
        slot = (*pair_key, job.mode)
        if slot in observed:
            raise ValueError("Multiple trials occupy one comparison slot")
        observed.add(slot)
        digest = digest_bytes(job.launch.model_dump_json().encode())
        if pairs.setdefault(pair_key, digest) != digest:
            raise ValueError("Paired modes must receive the same approved launch")
        entries[job.trial] = hash_file(path)
    required = set(product(cases, VARIANTS, range(1, 4), MODES))
    if observed != required or set(entries) != set(oracles) or set(entries) != set(metadata) or len(metadata) != len(review.trials):
        raise ValueError("Missing or extra trial slots in the frozen campaign")
    check_canary(public, review.private_canary)
    return {"release": review.release, "jobs": entries, "configuration": config_snapshot(cfg),
            "implementation_digest": code_digest(repo), "locale": review.locale, "chromium": review.chromium}


def verify_job(seal_path, job_path, repo, cfg):
    frozen = load(seal_path)
    if frozen["implementation_digest"] != code_digest(repo) or frozen["configuration"] != config_snapshot(cfg):
        raise ValueError("Implementation or run configuration differs from the seal")
    if frozen["jobs"].get(job_path.stem) != hash_file(job_path):
        raise ValueError("The reviewed job differs from the seal")
    return frozen["chromium"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("schedule")
    listing.add_argument("matrix", type=Path)
    listing.add_argument("output", type=Path)
    sealing = commands.add_parser("seal")
    for name in ("matrix", "runner", "evaluator"):
        sealing.add_argument(name, type=Path)
    audit = commands.add_parser("audit")
    audit.add_argument("runner", type=Path)
    audit.add_argument("evaluator", type=Path)
    args = parser.parse_args()
    if args.command == "schedule":
        if args.output.exists():
            raise ValueError("Write each private schedule to a new file")
        write(args.output, schedule(Matrix.model_validate(load(args.matrix))))
        return
    separated(args.runner, args.evaluator)
    review = Review.model_validate(load(args.evaluator / "review.json"))
    if args.command == "audit":
        check_canary(args.runner, review.private_canary)
    else:
        output = args.runner / "seal.json"
        if output.exists():
            raise ValueError("Use a new runner package to revise the seal")
        matrix = Matrix.model_validate(load(args.matrix))
        truth = GroundTruth.model_validate(load(args.evaluator / "truth.json"))
        frozen = seal(matrix, review, truth, args.runner, args.evaluator,
                      Path(__file__).resolve().parents[1], ModelBrowserSettings())
        write(output, frozen)
        write(args.evaluator / "sealed-inputs.json", {"public_seal": hash_file(output),
              "matrix": hash_file(args.matrix), "review": hash_file(args.evaluator / "review.json"),
              "truth": hash_file(args.evaluator / "truth.json")})


if __name__ == "__main__":
    main()

"""Command line interface: ``semantic-pipeline-validate``.

Validates one pipeline definition with :data:`PipelineValidatorConfig`
and prints (or writes) the validation report::

    semantic-pipeline-validate demo:DishacledPipeline
    semantic-pipeline-validate ex:MyPipeline -g my_pipeline.ttl -o report.ttl
    semantic-pipeline-validate --list

The file options are the same as for ``semantic-pipeline-compile``.

Exit codes: 0 valid, 1 invalid (spec 4.5: SHACL does not conform or a
channel does not match), 2 error.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from compilers import CompilationRunner, FileMaterializer, ValidationReportCompiler
from compilers.cli import (
    add_config_arguments,
    config_from_arguments,
    print_pipelines,
    summarize_validation,
)

from .pipeline_validator import PipelineValidatorConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="semantic-pipeline-validate",
        description="Validate a semantic pipeline definition without "
        "generating a project.",
    )
    add_config_arguments(parser)
    parser.add_argument(
        "-o",
        "--out",
        type=Path,
        metavar="FILE",
        help="write the validation report (Turtle) to FILE instead of stdout",
    )
    return parser


def lookup_report(build_graph) -> str:
    files = FileMaterializer(build_graph).files
    filename = ValidationReportCompiler.filename
    rows = files[files["filename"].astype(str) == filename]
    if rows.empty:
        raise RuntimeError(f"the build carries no {filename}")
    return str(rows.iloc[0]["content"])


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.list and args.pipeline_id is None:
        parser.error("a pipeline id is required (or use --list)")

    try:
        config = config_from_arguments(PipelineValidatorConfig, args)
        if args.list:
            print_pipelines(config)
            return 0
        runner = CompilationRunner(args.pipeline_id, config)
        report = lookup_report(runner.compile())
    except Exception as exc:  # noqa: BLE001 - report any failure as a clean CLI error
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    valid, summary = summarize_validation(runner)
    if args.out is None:
        print(report)
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")
    # The summary goes to stderr so stdout stays a clean Turtle document.
    print(summary, file=sys.stderr)
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())

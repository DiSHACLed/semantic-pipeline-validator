"""Smoke tests for the validator preset and its command line."""

from pathlib import Path

from compilers import DockerComposeCompiler, PipelineGeneratorConfig, ValidationReportCompiler
from rdflib import Graph

from semantic_pipeline_validator import PipelineValidator, PipelineValidatorConfig
from semantic_pipeline_validator.cli import main


def test_preset_files_exist():
    for path in [*PipelineValidatorConfig.graph_files, *PipelineValidatorConfig.inference_files]:
        assert Path(path).is_file(), path


def test_preset_runs_a_subset_of_the_generator_without_file_compilers():
    validator = set(PipelineValidatorConfig.compilers)
    assert validator <= set(PipelineGeneratorConfig.compilers)
    assert ValidationReportCompiler in validator
    assert DockerComposeCompiler not in validator


def test_list(capsys):
    assert main(["--list"]) == 0
    assert "demo:DishacledPipeline" in capsys.readouterr().out


def test_unknown_pipeline_is_a_clean_error(capsys):
    assert main(["demo:DoesNotExist"]) == 2
    assert "demo:DoesNotExist" in capsys.readouterr().err


def test_validates_the_demonstrator(tmp_path):
    report = tmp_path / "report.ttl"
    assert main(["demo:DishacledPipeline", "-o", str(report)]) == 0
    graph = Graph().parse(report)
    assert len(graph) > 0


def test_python_api_produces_only_the_report():
    val = PipelineValidator("demo:DishacledPipeline")
    val.compile()
    assert val.compilers[ValidationReportCompiler].conforms is True
    assert DockerComposeCompiler not in val.compilers

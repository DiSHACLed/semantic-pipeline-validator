# semantic-pipeline-validator

Reference implementation of the **validator** conformance class of the [Semantic Pipeline Specification](https://github.com/DiSHACLed/semantic-pipeline-specification#4-validation): it checks a pipeline definition against every shape that applies to it and produces a validation report, without generating a project.

As the specification puts it ([4.1](https://github.com/DiSHACLed/semantic-pipeline-specification#41-validation-input)), a standalone validator runs the build process with every compiler that shapes the build graph and with the validation of the finalize phase, but without the compilers whose only contribution is files. This package is exactly that: one preset, `PipelineValidatorConfig`, for the `CompilationRunner` of [semantic-pipeline-compiler](https://github.com/DiSHACLed/semantic-pipeline-compiler). The runner, the compilers (including `ValidationReportCompiler`), the shipped catalog and the inference rules all come from that package.

## Installation

Requires Python 3.11+.

```bash
pip install "semantic-pipeline-validator @ git+https://github.com/DiSHACLed/semantic-pipeline-validator@v0.1.0"
```

This also installs `semantic-pipeline-compiler` and `rdfine`.

## Command line

```bash
semantic-pipeline-validate --list                                  # pipelines in the shipped files
semantic-pipeline-validate demo:DishacledPipeline                  # report to stdout
semantic-pipeline-validate ex:MyPipeline -g my_pipeline.ttl -o report.ttl
```

| Option | Meaning |
| --- | --- |
| `PIPELINE_ID` | the `tcs:PipelineDefinition` to validate, as a CURIE bound in the loaded files or a full IRI |
| `-g, --graph FILE` | extra RDF file to load (your pipeline definition, catalog extensions, shapes); repeatable |
| `--no-default-graphs` | load only the `--graph` files, not the shipped catalog and example pipelines |
| `-r, --rules FILE` | extra inference-rule YAML; repeatable |
| `--no-default-rules` | do not apply the shipped inference rules |
| `-o, --out FILE` | write the report to `FILE` instead of stdout |
| `--list` | list the pipeline definitions in the loaded files and exit |

The options are the same as those of `semantic-pipeline-compile`. A one-line summary goes to stderr. The exit code is `0` if the pipeline is valid ([4.5](https://github.com/DiSHACLed/semantic-pipeline-specification#45-validation-report): the SHACL report conforms and no channel has `tcs:matches "false"`), `1` if it is not, and `2` on an error (e.g. an unknown pipeline id).

`python -m semantic_pipeline_validator` works as well.

## Python

```python
from compilers import ValidationReportCompiler
from semantic_pipeline_validator import PipelineValidator

val = PipelineValidator("demo:DishacledPipeline")
build_graph = val.compile()
val.compilers[ValidationReportCompiler].conforms            # SHACL result
val.compilers[ValidationReportCompiler].throughput_matches  # one row per channel
```

For your own files, build a `CompilationConfig` with the validator's compilers:

```python
from pathlib import Path
from compilers import CompilationConfig, CompilationRunner
from semantic_pipeline_validator import PipelineValidatorConfig

config = CompilationConfig(
    graph_files=[*PipelineValidatorConfig.graph_files, Path("my_pipeline.ttl")],
    inference_files=PipelineValidatorConfig.inference_files,
    compilers=PipelineValidatorConfig.compilers,
)
CompilationRunner("ex:MyPipeline", config).compile()
```

## What the preset contains

[`pipeline_validator.py`](src/semantic_pipeline_validator/pipeline_validator.py) declares the full configuration of a validation run: the catalog files, pipeline definitions and inference rules it loads (from the compiler's shipped `data/` folder), and the compilers it runs. Compared with the compiler's `PipelineGeneratorConfig`, it leaves out every file-emitting compiler and `DockerComposeCompiler`. The configuration is deliberately written out in full rather than derived from the generator's, so that each preset reads as a complete description of its run.

When a compiler that shapes the build graph is added to semantic-pipeline-compiler (for example a per-boundary compiler for a new framework), add it to `PipelineValidatorConfig` as well and raise the pinned compiler version in `pyproject.toml`.

## Limitations

Shape matching ([4.4](https://github.com/DiSHACLed/semantic-pipeline-specification#44-shape-matching)) is not connected to [shacl-containment](https://github.com/DiSHACLed/shacl-containment) yet, so every channel is reported as `tcs:matches "unknown"`. See the compiler's README.

## Development

```bash
git clone https://github.com/DiSHACLed/semantic-pipeline-validator
cd semantic-pipeline-validator
pip install -e ".[dev]"
pytest
```

To work against a local checkout of the compiler, install that one first with `pip install -e ../semantic-pipeline-compiler`, then this package with `pip install --no-deps -e .`.

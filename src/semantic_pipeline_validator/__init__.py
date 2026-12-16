"""Standalone validation of semantic pipeline definitions.

A :class:`compilers.CompilationRunner` configured with
:data:`PipelineValidatorConfig`: the shaping compilers of
semantic-pipeline-compiler plus the validation report, without any
file-emitting compiler.
"""

from .pipeline_validator import (
    DEFAULT_CATALOG_FILES,
    DEFAULT_INFERENCE_FILES,
    DEFAULT_PIPELINE_FILES,
    PipelineValidator,
    PipelineValidatorConfig,
)

__all__ = [
    "PipelineValidator",
    "PipelineValidatorConfig",
    "DEFAULT_CATALOG_FILES",
    "DEFAULT_PIPELINE_FILES",
    "DEFAULT_INFERENCE_FILES",
]

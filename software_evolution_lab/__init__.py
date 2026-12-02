"""Offline evolutionary scheduling policy laboratory."""

from .core import (
    LabError,
    baseline,
    canonical_digest,
    dispatch,
    evolve,
    execute,
    experiment,
    export_policy,
    load_config,
    load_dataset,
    pareto_fronts,
    species_signature,
    validate_config,
    validate_dataset,
    validate_genome,
)
from .reporting import render, render_studio

__version__ = "0.1.0"

__all__ = [
    "LabError", "baseline", "canonical_digest", "dispatch", "evolve",
    "execute", "experiment", "export_policy", "load_config", "load_dataset",
    "pareto_fronts", "render", "render_studio", "species_signature",
    "validate_config", "validate_dataset", "validate_genome",
]

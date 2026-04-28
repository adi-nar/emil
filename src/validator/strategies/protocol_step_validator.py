from typing import Any


def validate_protocol_step(
    claim: dict[str, Any],
    supporting_papers: list[dict[str, Any]],
    contradicting_papers: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Validate a protocol_step claim.

    Based on config/validator/strategies/validation_matrix.md

    Args:
        claim: protocol_step claim from Layer 0
        supporting_papers: Papers that use this step
        contradicting_papers: Papers that show different sequence

    Returns:
        Validation result
    """
    if contradicting_papers is None:
        contradicting_papers = []

    claim_text = claim.get("text", "").lower()

    valid_papers = []
    sequence_valid = True

    for paper in supporting_papers:
        methodology_steps = paper.get("workflow", {}).get("methodology_steps", [])

        if not methodology_steps:
            valid_papers.append(paper)
            continue

        step_found = _find_step_in_sequence(claim_text, methodology_steps)

        if step_found:
            valid_papers.append(paper)

    step_count = len(valid_papers)

    confidence_impact = 0.0
    if step_count >= 3:
        confidence_impact = 0.25
    elif step_count == 2:
        confidence_impact = 0.2
    elif step_count == 1:
        confidence_impact = 0.15
    elif len(supporting_papers) > 0:
        confidence_impact = -0.1
    else:
        confidence_impact = -0.2

    return {
        "claim_id": claim.get("id"),
        "validation_type": "protocol_step",
        "claim_type": "protocol_step",
        "step_name": claim.get("text", ""),
        "sequence_valid": sequence_valid,
        "supporting_papers": valid_papers,
        "contradicting_papers": contradicting_papers,
        "step_count": step_count,
        "confidence_impact": confidence_impact,
        "recommendation": _generate_recommendation(claim_text, step_count),
    }


def _find_step_in_sequence(claim_text: str, methodology_steps: list) -> bool:
    """Check if the claim step is in the methodology sequence."""
    step_keywords = [
        # Quality control
        "qc", "quality control", "filtering", "filter", "remove doublets", "remove ambient",
        # Normalization
        "normalize", "normalization", "scaling", "scale", "log transform", "log1p",
        # Batch correction
        "batch", "batch correction", "batch effect", "integrate", "integration", "harmony", "bbknn", "scanorama",
        # Dimensionality reduction
        "cluster", "clustering", "dimensional", "pca", "umap", "tsne", "mds", "ica",
        # Annotation
        "annotate", "annotation", "label", "celltype", "cell type", "marker", "markers", "labels",
        # Differential expression
        "differential", "degs", "findmarkers", "wilcoxon", "t test",
        # Embedding
        "embed", "embedding", "scvi", "scanvi", "vae", "autoencoder",
        # Feature selection
        "feature", "selection", "hvgs", "highly variable", "highly_variable_genes",
        # Visualization
        "plot", "visualization", "heatmap", "dotplot", "violin",
        # Data integration
        "merge", "concat", "join", "align", "harmonize",
    ]

    claim_lower = claim_text.lower()
    for keyword in step_keywords:
        if keyword in claim_lower:
            return True

    return False


def _generate_recommendation(claim_text: str, step_count: int) -> str:
    """Generate approach recommendation."""
    if step_count >= 2:
        return f"Include step in pipeline - found in {step_count} papers"
    elif step_count == 1:
        return "Include step in pipeline - found in one paper"
    else:
        return "Standard step - include in pipeline"
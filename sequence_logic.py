class SequenceError(ValueError):
    """Custom error for sequence processing."""


def _clean_sequence(seq: str) -> str:
    """Remove whitespace/newlines and convert to uppercase."""
    return "".join(seq.split()).upper()


def detect_sequence_type(seq: str) -> str:
    """
    Detect whether sequence is DNA or RNA.

    Returns:
        "DNA" or "RNA"

    Raises:
        SequenceError if mixed or invalid bases are found.
    """
    dna_bases = set("ATCGN")
    rna_bases = set("AUCGN")

    seq_set = set(seq)

    if "U" in seq_set and "T" in seq_set:
        raise SequenceError("Sequence contains both T and U (mixed DNA/RNA)")

    if seq_set <= dna_bases:
        return "DNA"

    if seq_set <= rna_bases:
        return "RNA"

    invalid = seq_set - (dna_bases | rna_bases)
    raise SequenceError(f"Invalid base(s): {', '.join(sorted(invalid))}")


def _complement(seq: str, seq_type: str) -> str:
    """Return complement based on sequence type."""
    if seq_type == "DNA":
        table = str.maketrans("ATCGN", "TAGCN")
    else:  # RNA
        table = str.maketrans("AUCGN", "UAGCN")

    return seq.translate(table)


def transform_sequence(seq: str, mode: str) -> tuple[str, str]:
    """
    Transform sequence based on mode with DNA/RNA autodetection.

    mode options:
    - "reverse"
    - "complement"
    - "reverse_complement"

    Returns:
        (result_sequence, sequence_type)
    """
    seq = _clean_sequence(seq)
    seq_type = detect_sequence_type(seq)

    mode = mode.lower()

    if mode == "reverse":
        return seq[::-1], seq_type

    elif mode == "complement":
        return _complement(seq, seq_type), seq_type

    elif mode in ("reverse_complement", "revcomp"):
        return _complement(seq, seq_type)[::-1], seq_type

    else:
        raise SequenceError(
            "Invalid mode. Use reverse, complement, or reverse_complement."
        )
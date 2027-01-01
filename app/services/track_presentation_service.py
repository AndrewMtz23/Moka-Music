"""Pure display values for the preview and playback status."""

from collections.abc import Callable, Mapping


def metadata_complete(metadata: Mapping[str, object]) -> bool:
    """Require the established playback fields and a nonnegative track number."""
    if not all(str(metadata.get(key, "") or "").strip() for key in ("title", "artist", "album", "year")):
        return False
    try:
        return int(str(metadata.get("track_number", ""))) >= 0
    except (ValueError, TypeError):
        return False


def quality_labels(quality: Mapping[str, object], translate: Callable[..., str]) -> list[str]:
    """Format cached quality fields without accessing files or audio decoders."""
    if quality.get("possibly_corrupt"):
        return [translate("library.issue.possibly_corrupt")]
    parts = []
    if quality.get("format"):
        parts.append(str(quality["format"]))
    if quality.get("bitrate_kbps"):
        parts.append(f"{quality['bitrate_kbps']} kbps")
    if quality.get("sample_rate"):
        parts.append(f"{float(quality['sample_rate']) / 1000:g} kHz")
    channels = str(quality.get("channels", ""))
    if channels:
        parts.append(translate(f"quality.{channels}") if channels in ("stereo", "mono") else channels)
    if quality.get("file_size_mb"):
        parts.append(f"{float(quality['file_size_mb']):.1f} MB")
    return parts

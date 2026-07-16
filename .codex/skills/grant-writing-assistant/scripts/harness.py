from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from grant_writer.harness import audit_response, build_packet, main, style_audit, validate_profile, validate_response, validate_schema

__all__ = ["audit_response", "build_packet", "style_audit", "validate_profile", "validate_response", "validate_schema"]


if __name__ == "__main__":
    main()

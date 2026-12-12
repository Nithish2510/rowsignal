"""RowSignal: offline data profiling and schema drift comparison."""

from .compare import compare_profiles
from .models import DatasetProfile, DriftReport, FieldProfile
from .profiler import profile_file

__version__ = "0.1.0"

__all__ = ["DatasetProfile", "DriftReport", "FieldProfile", "compare_profiles", "profile_file"]

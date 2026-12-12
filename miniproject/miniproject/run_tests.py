import sys
import os

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "backend")))

from tests.test_constraints import test_hard_constraint_solving
from tests.test_fixed_periods import test_fixed_periods_are_never_modified
from tests.test_nep_multidisciplinary import test_nep_multidisciplinary_elective_clash_avoidance
from tests.test_partial_regeneration import test_partial_regeneration_preserves_unaffected_slots
from tests.test_conflict_checker import test_conflict_checker_detects_faculty_clash

def run_all():
    tests = [
        ("Hard Constraint Solving & Conflict-Free Schedule", test_hard_constraint_solving),
        ("Fixed Periods Invariance (Locked slots never modified)", test_fixed_periods_are_never_modified),
        ("NEP 2020 Multidisciplinary Elective Clash Avoidance", test_nep_multidisciplinary_elective_clash_avoidance),
        ("Intelligent Partial Regeneration & Minimal Churn", test_partial_regeneration_preserves_unaffected_slots),
        ("Independent Conflict Checker Detection & Reporting", test_conflict_checker_detects_faculty_clash),
    ]

    print("=" * 70)
    print("AI TIMETABLE ENGINE TEST SUITE (SIH25091 — NEP 2020)")
    print("=" * 70)
    passed = 0
    for name, func in tests:
        try:
            func()
            print(f"  [PASSED] {name}")
            passed += 1
        except Exception as e:
            print(f"  [FAILED] {name}")
            print(f"           Error: {e}")

    print("=" * 70)
    print(f"Results: {passed}/{len(tests)} tests passed successfully.")
    print("=" * 70)
    if passed == len(tests):
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    run_all()

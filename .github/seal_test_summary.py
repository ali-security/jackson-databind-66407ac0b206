"""Print a Surefire test summary (totals + every skipped test with its reason).

Runs after `mvn verify` so the count and skip report are the last lines of the log.
"""
import glob
import sys
import xml.etree.ElementTree as ET

files = sorted(glob.glob("target/surefire-reports/TEST-*.xml"))
if not files:
    print("TEST SUMMARY: no surefire reports found")
    sys.exit(1)

total = failures = errors = skipped = 0
skips = []
for path in files:
    suite = ET.parse(path).getroot()
    total += int(suite.get("tests", 0))
    failures += int(suite.get("failures", 0))
    errors += int(suite.get("errors", 0))
    skipped += int(suite.get("skipped", 0))
    for case in suite.iter("testcase"):
        skip = case.find("skipped")
        if skip is not None:
            reason = skip.get("message") or (skip.text or "").strip() or "@Ignore (no message)"
            skips.append("%s.%s: %s" % (case.get("classname"), case.get("name"), reason))

passed = total - failures - errors - skipped
print("TEST SUMMARY: %d suites, Tests run: %d, Passed: %d, Failures: %d, Errors: %d, Skipped: %d"
      % (len(files), total, passed, failures, errors, skipped))
for line in skips:
    print("SKIPPED " + line)
sys.exit(1 if failures or errors else 0)

"""Prints every failed surefire test as a GitHub annotation, so it shows on the run page."""
import glob
import sys
import xml.etree.ElementTree as ET


def escape(text):
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


for path in sorted(glob.glob(f"{sys.argv[1]}/TEST-*.xml")):
    for case in ET.parse(path).getroot().iter("testcase"):
        for problem in [*case.findall("failure"), *case.findall("error")]:
            name = f"{case.get('classname', '').rsplit('.', 1)[-1]}.{case.get('name')}"
            print(f"::error title={escape(name)}::{escape((problem.text or problem.get('message') or '')[:3000])}")

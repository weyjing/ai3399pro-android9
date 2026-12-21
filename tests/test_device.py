import os
from pathlib import Path
from subprocess import run
import tempfile
import unittest


class Device(unittest.TestCase):
    def test_snapshot(self):
        command = Path(__file__).resolve().parents[1] / 'tools/inspect-device.sh'
        with tempfile.TemporaryDirectory() as d:
            adb = Path(d) / 'adb'
            adb.write_text("""#!/bin/bash
[[ $1 == -s && $2 == fixture ]] || exit 2
case "$3 $4" in
    'get-state ') echo device;;
    'shell getprop ro.build.version.sdk') echo 28;;
    'shell getprop sys.boot_completed') echo 1;;
    'shell ss -lnt') printf '%s\\n' "$LIST";;
    'shell getprop '*|'shell wm size'|'shell wm density') echo fixture;;
    *) exit 3;;
esac
""")
            adb.chmod(0o755)
            for lines, ok in [('Local Address:Port\nLISTEN *:22 ', True),
                              ('Local Address:Port\nLISTEN [::]:5555  *:*', False),
                              ('', False)]:
                env = dict(os.environ, PATH=d+':'+os.environ['PATH'], LIST=lines)
                result = run([command, 'fixture'], capture_output=True, env=env)
                self.assertEqual(result.returncode == 0, ok, result.stderr)


if __name__ == '__main__':
    unittest.main()

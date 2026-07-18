import subprocess
import pytest

def run(args, stdin=None):
    return subprocess.run(["./executable", *args], input=stdin, capture_output=True, text=True)

class TestRequiredFlags:
    def test_no_directory_nor_command(self):
        r = run([])
        # No args shows help
        assert r.returncode == 0
        assert "Usage:" in r.stdout

    def test_directory_flag_short(self):
        r = run(["-d", "/tmp/testdir1"])
        # Without --dry-run it tries to actually create repo, but without network/gh it will fail
        # We only care it exits non-zero and mentions error, not crash
        assert r.returncode != 0

    def test_directory_flag_long(self):
        r = run(["--directory", "/tmp/testdir2"])
        assert r.returncode != 0

    def test_directory_equals(self):
        r = run(["--directory=/tmp/testdir3"])
        assert r.returncode != 0

    def test_directory_dot(self):
        r = run(["-d", "."])
        assert r.returncode != 0

    def test_directory_flag_missing_arg(self):
        r = run(["-d"])
        assert r.returncode == 1
        assert "flag needs an argument" in r.stderr or "flag needs an argument" in r.stdout

    def test_directory_long_missing_arg(self):
        r = run(["--directory"])
        assert r.returncode == 1
        assert "flag needs an argument" in r.stderr or "flag needs an argument" in r.stdout

    def test_directory_only_flag_no_val(self):
        r = run(["-d", ""])
        assert r.returncode == 1
        # empty directory leads to help output since no directory specified

    def test_dry_run_without_directory(self):
        r = run(["--dry-run"])
        assert r.returncode == 0
        assert "Usage:" in r.stdout  # shows help because no -d

    def test_dry_run_with_directory(self):
        r = run(["-d", "/tmp/test_dry", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout
        assert "Would create project directory" in r.stdout

    def test_directory_existing_path(self):
        r = run(["-d", "/tmp", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_directory_nonexistent_path(self):
        r = run(["-d", "/nonexistent_dir_xyz", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_directory_with_trailing_slash(self):
        r = run(["-d", "/tmp/test/", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_directory_with_special_chars(self):
        r = run(["-d", "/tmp/test-space_dir", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_directory_unicode(self):
        r = run(["-d", "/tmp/éàñ", "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_directory_very_long(self):
        long_path = "/tmp/" + "a" * 200
        r = run(["-d", long_path, "--dry-run"])
        assert r.returncode == 0
        assert "[DRY RUN]" in r.stdout

    def test_multiple_directories(self):
        r = run(["-d", "/tmp/a", "-d", "/tmp/b", "--dry-run"])
        assert r.returncode == 0
        # The last value takes precedence
        assert "Directory: /tmp/b" in r.stdout

    def test_directory_with_help(self):
        r = run(["-d", "/tmp", "--help"])
        assert r.returncode == 0
        # help should still show
        assert "Usage:" in r.stdout
        assert "Flags:" in r.stdout

    def test_directory_with_version(self):
        r = run(["-d", "/tmp", "version"])
        assert r.returncode == 0
        assert "gitstart version" in r.stdout

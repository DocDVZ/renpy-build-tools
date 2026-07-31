# tests/test_archive_utils.py
"""
Unit tests for asset pack/unpack encryption utility in archive_utils.py
"""

import os
import sys
import shutil
import tempfile
import unittest
from unittest.mock import patch

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENPY_TOOLS_DIR = os.path.join(PROJECT_ROOT, ".renpy-tools")
if RENPY_TOOLS_DIR not in sys.path:
    sys.path.insert(0, RENPY_TOOLS_DIR)

import archive_utils
import env_utils


class TestArchiveUtils(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = self.temp_dir.name
        self.src_dir = os.path.join(self.project_dir, "assets")
        self.dst_dir = os.path.join(self.project_dir, "assets-archive")
        self.unpacked_dir = os.path.join(self.project_dir, "assets-restored")

        # Create dummy source directory structure
        os.makedirs(os.path.join(self.src_dir, "nested"), exist_ok=True)
        with open(os.path.join(self.src_dir, "img1.png"), "wb") as f:
            f.write(b"PNG_DATA_1")
        with open(os.path.join(self.src_dir, "img2.png"), "wb") as f:
            f.write(b"PNG_DATA_2")
        with open(os.path.join(self.src_dir, "nested", "img3.png"), "wb") as f:
            f.write(b"PNG_DATA_3")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_pack_unpack_unencrypted(self):
        # Pack without encryption key
        archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])

        # Verify output archives exist
        root_zip = os.path.join(self.dst_dir, "assets.zip")
        nested_zip = os.path.join(self.dst_dir, "nested", "nested.zip")
        self.assertTrue(os.path.exists(root_zip))
        self.assertTrue(os.path.exists(nested_zip))

        # Unpack back
        archive_utils.unpack_assets(self.project_dir, [self.dst_dir, self.unpacked_dir])

        # Check restored files
        self.assertTrue(os.path.exists(os.path.join(self.unpacked_dir, "img1.png")))
        self.assertTrue(os.path.exists(os.path.join(self.unpacked_dir, "img2.png")))
        self.assertTrue(os.path.exists(os.path.join(self.unpacked_dir, "nested", "img3.png")))

        with open(os.path.join(self.unpacked_dir, "img1.png"), "rb") as f:
            self.assertEqual(f.read(), b"PNG_DATA_1")
        with open(os.path.join(self.unpacked_dir, "nested", "img3.png"), "rb") as f:
            self.assertEqual(f.read(), b"PNG_DATA_3")

    def test_pack_unpack_encrypted(self):
        # Create .env with secret key
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("RPT_ENCRYPTION_KEY=test_secret_passphrase_123\n")

        # Pack with encryption
        archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])

        # Verify output encrypted archives exist
        root_enc = os.path.join(self.dst_dir, "assets.zip.enc")
        nested_enc = os.path.join(self.dst_dir, "nested", "nested.zip.enc")
        self.assertTrue(os.path.exists(root_enc))
        self.assertTrue(os.path.exists(nested_enc))

        # Unpack back
        archive_utils.unpack_assets(self.project_dir, [self.dst_dir, self.unpacked_dir])

        # Check restored contents
        with open(os.path.join(self.unpacked_dir, "img1.png"), "rb") as f:
            self.assertEqual(f.read(), b"PNG_DATA_1")
        with open(os.path.join(self.unpacked_dir, "nested", "img3.png"), "rb") as f:
            self.assertEqual(f.read(), b"PNG_DATA_3")

    def test_differential_backup(self):
        # First pack & unpack
        archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])
        archive_utils.unpack_assets(self.project_dir, [self.dst_dir, self.unpacked_dir])

        # Modify one file in unpacked destination
        modified_file = os.path.join(self.unpacked_dir, "img1.png")
        with open(modified_file, "wb") as f:
            f.write(b"MODIFIED_LOCAL_CHANGES")

        # Unpack again over existing destination
        archive_utils.unpack_assets(self.project_dir, [self.dst_dir, self.unpacked_dir])

        # Verify modified file was overwritten with original archive content
        with open(modified_file, "rb") as f:
            self.assertEqual(f.read(), b"PNG_DATA_1")

        # Verify backup directory was created containing the modified file
        bkp_dirs = [d for d in os.listdir(self.unpacked_dir) if d.startswith("rpt-bkp-")]
        self.assertEqual(len(bkp_dirs), 1)

        bkp_file = os.path.join(self.unpacked_dir, bkp_dirs[0], "img1.png")
        self.assertTrue(os.path.exists(bkp_file))
        with open(bkp_file, "rb") as f:
            self.assertEqual(f.read(), b"MODIFIED_LOCAL_CHANGES")

    def test_skip_backup_folders(self):
        # Create a backup folder inside source
        bkp_dir = os.path.join(self.src_dir, "rpt-bkp-20260101_000000")
        os.makedirs(bkp_dir, exist_ok=True)
        with open(os.path.join(bkp_dir, "old_file.png"), "wb") as f:
            f.write(b"OLD_BACKUP_DATA")

        archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])
        archive_utils.unpack_assets(self.project_dir, [self.dst_dir, self.unpacked_dir])

        # Verify backup dir was skipped and not restored in unpacked assets
        self.assertFalse(os.path.exists(os.path.join(self.unpacked_dir, "rpt-bkp-20260101_000000")))

    def test_alias_resolution(self):
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("alias.my_assets=assets assets-archive\n")

        # Pack using alias name
        archive_utils.pack_assets(self.project_dir, ["my_assets"])
        self.assertTrue(os.path.exists(os.path.join(self.dst_dir, "assets.zip")))

    def test_size_thresholds(self):
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            # Set tiny warning and limit thresholds for testing (in MB)
            f.write("RPT_PACK_WARN_MB=0.000001\nRPT_PACK_LIMIT_MB=0.000005\n")

        # Exceed limit should raise ValueError
        with self.assertRaises(ValueError) as ctx:
            archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])
        self.assertIn("exceeds maximum limit", str(ctx.exception))

    def test_obfuscate_paths(self):
        env_path = os.path.join(self.project_dir, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("RPT_OBFUSCATE_PATHS=true\n")

        archive_utils.pack_assets(self.project_dir, [self.src_dir, self.dst_dir])

        # Root zip name should be un-obfuscated or hashed, subfolder should be hashed
        dst_subdirs = [d for d in os.listdir(self.dst_dir) if os.path.isdir(os.path.join(self.dst_dir, d))]
        self.assertEqual(len(dst_subdirs), 1)
        self.assertNotEqual(dst_subdirs[0], "nested")
        self.assertEqual(len(dst_subdirs[0]), 16)  # 16-char sha256 prefix


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/python3
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_own_module
short_description: Create/update a text file with provided content
version_added: "1.0.0"
description:
  - Creates a text file on a remote host at the given path with the provided content.
  - Idempotent: changes only when content differs.
options:
  path:
    description:
      - Absolute path to the file to create/update.
    required: true
    type: str
  content:
    description:
      - Text content to write into the file.
    required: true
    type: str
  mode:
    description:
      - File mode (octal string), e.g. 0644.
    required: false
    type: str
    default: "0644"
  create_dirs:
    description:
      - Create parent directories if they do not exist.
    required: false
    type: bool
    default: true
author:
  - Your Name (@yourGitHubHandle)
'''

EXAMPLES = r'''
- name: Create file
  my_own_module:
    path: /tmp/hello.txt
    content: "hello\n"

- name: Update file with different content (changed=true)
  my_own_module:
    path: /tmp/hello.txt
    content: "new content\n"
'''

RETURN = r'''
changed:
  description: Whether the file was changed.
  type: bool
  returned: always
path:
  description: File path.
  type: str
  returned: always
checksum:
  description: SHA1 checksum of the resulting content.
  type: str
  returned: always
'''

import os
import hashlib
from ansible.module_utils.basic import AnsibleModule


def sha1_text(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def read_file_text(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def write_file_text(module: AnsibleModule, path: str, content: str, mode_str: str):
    # atomic_write works with bytes
    b = content.encode("utf-8")
    module.atomic_move(module.tmpdir + "/.tmp_written", path)  # ensure tmpdir exists (noop move later)

    # create temp file in module.tmpdir and then atomic_move
    tmp_path = os.path.join(module.tmpdir, "ansible_my_own_module.tmp")
    with open(tmp_path, "wb") as f:
        f.write(b)

    module.atomic_move(tmp_path, path)

    # apply mode
    try:
        mode = int(mode_str, 8)
        os.chmod(path, mode)
    except Exception as e:
        module.fail_json(msg=f"Failed to chmod {path} to {mode_str}: {e}")


def run_module():
    module_args = dict(
        path=dict(type='str', required=True),
        content=dict(type='str', required=True),
        mode=dict(type='str', required=False, default="0644"),
        create_dirs=dict(type='bool', required=False, default=True),
    )

    result = dict(
        changed=False,
        path="",
        checksum="",
    )

    module = AnsibleModule(argument_spec=module_args, supports_check_mode=True)

    path = module.params["path"]
    content = module.params["content"]
    mode_str = module.params["mode"]
    create_dirs = module.params["create_dirs"]

    result["path"] = path
    result["checksum"] = sha1_text(content)

    # validate path
    if not path.startswith("/"):
        module.fail_json(msg="Parameter 'path' must be an absolute path (start with /).", **result)

    parent = os.path.dirname(path) or "/"
    if create_dirs and parent not in ("/", ""):
        try:
            os.makedirs(parent, exist_ok=True)
        except Exception as e:
            module.fail_json(msg=f"Failed to create parent directory {parent}: {e}", **result)

    current = read_file_text(path)
    need_change = (current is None) or (current != content)

    if module.check_mode:
        result["changed"] = need_change
        module.exit_json(**result)

    if need_change:
        try:
            # ensure tmpdir exists (Ansible creates it); do atomic write + chmod
            # simpler: write directly then chmod; но atomic_move надежнее на реальных хостах
            tmp_path = os.path.join(module.tmpdir, "ansible_my_own_module.tmp")
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(content)
            module.atomic_move(tmp_path, path)

            mode = int(mode_str, 8)
            os.chmod(path, mode)

        except Exception as e:
            module.fail_json(msg=f"Failed to write file {path}: {e}", **result)

        result["changed"] = True

    module.exit_json(**result)


def main():
    run_module()


if __name__ == '__main__':
    main()

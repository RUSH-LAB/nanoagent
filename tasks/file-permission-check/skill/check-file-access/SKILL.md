---
name: check-file-access
description: Work out from saved ls -l and getfacl output and the passwd and group files whether Linux users can read, write, list, create in or delete a path, and where access stops.
---

# Can this user get to that file?

Use the saved Linux server records to check each requested action. Identify the people and their groups from `/etc/passwd` and `/etc/group`, `getent` output or `id` output. Find the paths and permissions in the saved `ls` and `getfacl` listings. A listing can come from a different account than the one whose access you are checking.

The listings cover every directory on the way to each path asked about, `/` included. There are no symlinks. Nothing beyond these permissions is involved: no SELinux, no capabilities, no read-only mounts, no `sudo`. Use the files as given; never assume a change someone says they are about to make.

## Who a user is

- A user's id and primary group come from their `/etc/passwd` line (`name:x:uid:gid:...`). The primary group is the group with that gid in `/etc/group`, whether or not the group's line lists the user.
- Their other groups are every `/etc/group` line (`name:x:gid:member,member,...`) that lists them as a member.
- An `id` line for a user (`uid=... gid=... groups=...`) gives all of their groups directly.
- **root** (uid 0) is allowed every action here, whatever the permissions.

## Reading the permissions

An `ls -l` line starts with the type (`d` for a directory, `-` for a file) and nine permission letters: owner, group, other, each `r`, `w`, `x` or `-`. Then come the link count, the owner, the group, the size, the date and the name. With `ls -la <dir>`, the entry `.` is that directory and `..` its parent; with `ls -ld`, the name is the full path.

- In an `x` position, `s` means execute plus setuid or setgid, and `S` means setuid or setgid without execute. In the other class, `t` means execute plus the **sticky bit** and `T` means the sticky bit without execute. Setuid and setgid don't change access; the sticky bit does (below).
- A `+` right after the nine letters means the path has an access control list (ACL), and its `getfacl` output decides. Then the group letters `ls` shows are the ACL's mask, not the owning group's permissions.

Treat the path after `# file:` as absolute. `getfacl` usually drops the leading `/` and `getfacl -p` keeps it. The entries are `user::` (the owner), `user:<name>:` (a named user), `group::` (the owning group), `group:<name>:` (a named group), `mask::` and `other::`. The `#effective:` comments only repeat what the mask does. Entries starting with `default:` only set the ACL that new files in the directory will get. They grant nothing on the directory itself.

## Whether a user has a set of permissions on a path

Take the first of these that applies, in this order:

1. The user owns the path: the owner entry decides.
2. A named user entry for the user: that entry, limited by the mask, decides.
3. The user is in the owning group or in any group with a named group entry: allowed if at least one of those matching entries, limited by the mask, has all the permissions needed; otherwise denied. Never fall through to other.
4. Otherwise the other entry decides.

"Limited by the mask" means only permissions in both the entry and the mask count. Without an ACL there are no named entries and no mask: owner, then owning group, then other, from the nine letters.

## What each action needs

Check in this order and stop at the first check that fails:

1. **Every directory on the way**, from `/` down to the folder the path is in, needs `x`.
2. Then, by action:
   - **read** a file: `r` on the file.
   - **write** a file (save changes to it): `w` on the file.
   - **list** a folder (see what's in it, with details): `rx` on the folder.
   - **create** a new file or folder in a folder: `wx` on the folder.
   - **delete** a file or folder (renaming or moving it away is the same): `wx` on the folder it is in. Nothing on the file itself counts. Then, if that folder has the sticky bit, the user must also own the thing deleted or own the folder.

## Output format

You may briefly explain your decisions before the answer. End the reply with `<answer>`, one line per user, action and path asked about, and `</answer>`, each on a line of its own. Each line is the login name, a space, the action (`read`, `write`, `list`, `create` or `delete`), a space, the absolute path (for create, the folder), a colon, a space and one of the following values.

- `allowed`;
- `denied at <path>, needs <permissions>`, naming the path of the first check that fails and the permissions that check needs, in `rwx` order (`x`, `r`, `w`, `rx` or `wx`);
- `denied at <folder>, sticky`, when only the sticky bit stops a delete.

Put the lines in order of login name, then path, then action in the order read, write, list, create, delete (plain string order for names and paths). For example:

```
<answer>
inez list /archive/art: allowed
inez create /archive/art: denied at /archive/art, needs wx
max delete /scratch/map.svg: denied at /scratch, sticky
</answer>
```

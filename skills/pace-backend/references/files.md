# Files

**Apply:** accepting uploads, serving downloads, or building a path or storage key.  
**Skip:** no file content or path comes from, or goes to, a user.  
**See also:** security-tenancy (authorization), personal-data (retention).

## Rules

- **FILE-01** — **Always.** Never build a storage path from a user-supplied filename. (§18)
- **FILE-02** — Detect the type from the bytes, and limit the size while reading, not after. (§18)
- **FILE-03** — **Always.** Authorize downloads as strictly as any other read. (§18)
- **FILE-04** — Scope storage keys to the tenant and clean up files that are no longer needed. (§18)

## Chapter 18: Handle Files Safely

File upload and download paths are security boundaries. A file endpoint must not trust the filename, the extension, the declared MIME type, or the caller's claims.

The agent accounts for: size limits, MIME and extension validation (by content, not just the claimed type), malware scanning where required, public/private access rules, signed URLs, storage permissions, path-traversal prevention, metadata stripping where needed, lifecycle cleanup, tenant isolation, and download authorization.

```python
# WRONG — path traversal: a filename of "../../etc/passwd" escapes the directory
path = os.path.join(UPLOAD_DIR, request.filename)

# RIGHT — generate the storage name; never derive the path from user input
ext = validate_content_type(file.content_stream)     # sniff actual bytes
if file.size > MAX_UPLOAD_BYTES:
    raise ValidationError("file too large")
key = f"{tenant_id}/{uuid4()}{ext}"                   # opaque, tenant-scoped key
storage.put(key, file.content_stream)
```

Downloads enforce authorization too: a user who can reach a file URL must still be checked against ownership before the bytes are served.

**Common mistake:** building a filesystem path from the uploaded filename (path traversal), or trusting the `Content-Type` header instead of inspecting the actual bytes.

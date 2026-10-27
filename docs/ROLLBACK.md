# Emergency Rollback & Recovery Guide (S-Group Gateway)
Standard: ASD-STE100 Simplified Technical English · Habit 09

## 1. The 60-Second Emergency U-Turn

If a production defect occurs after deployment, execute this single command in terminal to restore the previous stable baseline:

```bash
git checkout 0b963c0
```

To roll back all modified working files while retaining git history:
```bash
git restore .
git clean -fd
```

---

## 2. Commit Baseline Reference

| Item | Value |
| :--- | :--- |
| **Last Stable Commit (Pre-Migration):** | `0b963c0` (`feat(ui): rename navigation tabs to Document Audit and 3-Way Match`) |
| **Current Target Commit:** | Working Tree Migration (`feat: harmonize S-Group Gateway corporate brand & deterministic test suite`) |
| **Database File:** | `sgroup_gateway.db` (Backup: copy `sgroup_gateway.db` to `sgroup_gateway.db.bak` before schema changes) |
| **Maximum Recovery Time:** | < 60 seconds |

---

## 3. Database Rollback Procedure
If the SQLite database schema requires reversal:
1. Stop the application server:
   ```bash
   # Press Ctrl+C in terminal running python run.py
   ```
2. Restore database backup:
   ```powershell
   Copy-Item -Path "sgroup_gateway.db.bak" -Destination "sgroup_gateway.db" -Force
   ```
3. Restart application server:
   ```bash
   python run.py
   ```
4. Verify health probe:
   ```bash
   curl http://localhost:8000/health
   ```

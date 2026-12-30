# Migrations

**Apply:** changing a schema or backfilling data.  
**Skip:** only queries or application code change.  
**See also:** data-concurrency (constraints, indexes), agent-safety (before running one anywhere shared).

## Rules

- **MIG-01** — Stage risky changes: expand, dual-write, backfill, switch reads, contract. *Skip if:* the table is new or has never been deployed. (§25.1)
- **MIG-02** — Backfill in controlled batches, not one locking update. (§25.1)
- **MIG-03** — **Always.** Call out destructive or irreversible steps explicitly. (§25.2)
- **MIG-04** — Build indexes on large tables without blocking writes. (§25.2)

## Chapter 25: Treat Migrations as Risky

Schema changes touch persistent data and run against tables that already hold it. They deserve more caution than ordinary code, and they cannot simply be "rolled back" once data has been written under the new shape.

The agent considers: backward compatibility, deployment order, rollback behavior, performance on large tables, locking risk, default values, nullable transitions, data backfills, index-creation strategy, and read/write compatibility during the rollout window when old and new code run side by side.

### 25.1 Expand, migrate, contract

A risky schema change is staged so that old and new code can coexist during deployment:

1. **Expand:** add the new nullable column or new table. Old code ignores it.
2. **Dual-write:** deploy code that writes both the old and new structures.
3. **Backfill:** populate existing rows in controlled batches, not one giant locking update.
4. **Switch reads:** move reads to the new structure once it is fully populated.
5. **Contract:** remove the old structure only after the new one is verified.

A single migration that renames a column and deploys with code expecting the new name will break every running instance during the rollout, because old and new code briefly run together.

### 25.2 Destructive changes need explicit warning

Dropping a column, dropping a table, or a non-reversible data transformation is called out explicitly, with justification, never slipped into a routine migration. Creating an index on a large table uses the non-blocking path where the database offers one (e.g. `CREATE INDEX CONCURRENTLY`), because a plain index build can lock writes.

**Common mistake:** the agent generates a migration that adds a `NOT NULL` column with no default to a populated table, or renames a column in one step — both of which fail or cause downtime the moment real data and a rolling deploy are involved.

# Workflows — Generalized

Step-by-step recipes for **any** project. Each step marks its **approval gate**:

- 🟢 = free to run (record in the work log)
- 🟡 = announce in one line before running
- 🔴 = ⚠️ CRITICAL approval block required (see AGENTS.md §3) — **never self-approved**

All paths assume you're in the active project folder: `projects/<project-slug>/`.
Pick the **lane** that matches your project type; the discipline (gates, evidence, isolation)
is identical across lanes.

---

## W0 · Project intake (every new project, always first)

```
1.  🟢 Confirm project folder exists:  projects/<project-slug>/
2.  🟢 Create layout:   input/  work/  analysis/  output/
3.  🟢 Copy the source/evidence into input/   (files, data, snapshots the user provides)
4.  🟢 Record evidence: sha256sum (or your hash tool) over input/  →  REPORT.md §1
5.  🟢 Create STATE.md, REPORT.md, MAP.md from docs/templates/
6.  🟡 State intake scope + authorization (AGENTS.md §4): "authorized to analyze? / task scope = …"
7.  🔴 if the user asks to *move/delete* an original source → run `scripts/pre_delete_check.py` → approval block
8.  Proceed to W1 (first-pass review) — MANDATORY before anything else
```

**Rule:** `input/` is read-only evidence/source from this moment on.

---

## W1 · Mandatory first-pass review (domain-appropriate)

**Security / RE / malware lane**
```
1.  🟢 Identity        who signed / published the artifact? (signature, manifest, provenance)
2.  🟢 Decompile       unpack to readable form into work/   (e.g. jadx/apktool for Android, objdump for native)
3b. 🟢 Symbol map      generate a class/method index → analysis/symbols.txt (e.g. `scripts/gen_symbol_map.py` for Java); **grep IT before reading full files** (AGENTS.md §7)
3.  🟢 Pattern sweep   grep/scan the tree for:
      - exfiltration:  network sinks, base64 blobs, hex runs, XOR loops, dynamic code loaders
      - secrets:       api[_-]?key, AKIA[0-9A-Z]{16}, -----BEGIN, Bearer, hardcoded creds
      - evasion:       env/OS checks, emulator/VM detection, obfuscation markers
      - C2/links:      http(s)://, .onion, intent/sms/tel schemes, IP literals
4b. 🟡 Sensitive-data MUST-FLAG (AGENTS.md §4): PII, credentials, identifiers, financial/health
      data → a §3 finding, never "informational". Severity floor HIGH if it can leave the
      environment or feeds fingerprinting.
5.  🟢 Static scanner  run the project's scanner (e.g. MobSF, Semgrep, Bandit) → save report to analysis/
6.  🟢 Triage          verify each hit in the source (kill false positives)
7.  🟡 Report          findings → REPORT.md §3 (severity + location + recommendation); present to user
8.  🔴 STOP RULE       CRITICAL risk indicators (malware / active exfil / destructive bug) → halt, report, wait
                         user chooses: (a) halt + close-out, (b) deep-dive before deciding,
                         (c) proceed with caution (log the choice in REPORT.md §1)
```

**Software-development lane**
```
1.  🟢 Requirements    confirm the "done" criteria + acceptance tests with the user
2.  🟢 Architecture    entry points, data flow, storage, external deps → REPORT.md §2
3.  🟢 Dependency audit list libraries + versions + licenses (e.g. npm audit, pip-audit, go list -m)
4.  🟢 Secret audit    scan repo for committed secrets (gitleaks/trufflehog or grep) → §3 finding
5.  🟡 Build           first build into the project folder (🟡 on first run: dependency download)
6.  🔴 STOP RULE       a destructive/data-losing bug in scope → halt, report, wait
                         user chooses: (a) halt + close-out, (b) deep-dive before deciding,
                         (c) proceed with caution (log the choice in REPORT.md §1)
```

**Data / ML / research lane**
```
1.  🟢 Provenance      where the data came from, license, consent — record in REPORT.md §1
2.  🟢 Schema          fields, types, sizes, missingness → REPORT.md §2
3.  🟢 Leakage/PII     scan for PII, secrets, train/test leakage → §3 finding (MUST-FLAG)
4.  🟢 Baseline        minimal reproducible baseline (fit/train) into work/
5.  🔴 STOP RULE       confirmed leaked/private data in scope → halt, report, wait
                         user chooses: (a) halt + close-out, (b) deep-dive before deciding,
                         (c) proceed with caution (log the choice in REPORT.md §1)
```

**Exit criteria (all lanes):** the user has seen the findings table and said proceed (or not).

---

## W2 · Analysis / deep-dive

```
1.  🟢 Map the structure   (package/module tree, top levels)
2.  🟢 Entry points & data flow   where data enters and exits (storage, network, logs)
3.  🟢 Dependencies & versions   list + licenses
4.  🟢 Write REPORT.md §2 (Architecture)   — state obfuscation/complexity honestly
```

Tip: open the IDE/reader in a second window while the agent walks the tree — you explore, agent records.

---

## W3 · Build / modify (into the session folder)

```
1.  🟢 Decide the target   which artifact to change and why
2.  🟢 Copy the tree       copy input/work → work/ or a new revision  (preserve the original)
3.  🟢 Edit                each edit → work log (what, why, expected effect)
4.  🟢 Build               build into output/   (🟡 on first run: dependency download)
5.  🟡 Test                run in the isolated environment → capture logs/screenshots to analysis/
6.  🟢 Iterate             bump the revision suffix; NEVER overwrite earlier outputs
7.  🔴 Any change touching data outside the workspace, or a destructive/overwriting op → approval block
```

**Rules:** originals in `input/` are never touched; every output is immutable once produced;
edits are logged in the work log (what, why, expected effect).

---

## W4 · Verification & close-out

```
1.  🟢 Verify            acceptance tests pass / findings re-checked / health re-scored
2.  🟡 Update            REPORT.md §6 (Health) + §7 (Summary) + work log
3.  🟢 Checkpoint        append memory/ entry (T2), refresh STATE.md (T1), update MAP.md (T3)
4.  🟢 Commit            git add -A && git commit -m "<project>: <milestone>"   (audit backbone)
5.  🟡 Present           summarize to the user in plain language: what changed, risks left, next steps
```

---

## W5 · Isolation environment operations (shared helper)

For any lane that must **execute untrusted or target code**, do it inside the isolated environment
(VM / container / sandboxed runtime) — never on the host (AGENTS.md §2.5).

```
Boot      🟢  start the isolated environment (VM/container)   (🟡 first boot in a session)
Install   🟢  install the target into it
Run       🟢  launch + capture (logs, screenshots, captures) into analysis/
Isolate   🟡  network policy: keep it OFF unless the task needs it; re-enable only per-run
Reset     🟡  restore a known-good snapshot / wipe data between targets to avoid cross-test contamination
```

**Rule:** the isolated environment is a fresh, disposable context per target. State does not leak
between targets.

---

## Choosing a lane

| If the project is… | Use lane |
|---|---|
| a security audit / RE / malware analysis | Security lane (W1) + Isolation env (W5) |
| a web / mobile / CLI app | Dev lane (W1) |
| a data / ML / research build | Data lane (W1) |
| mixed | run each applicable lane; they're independent |

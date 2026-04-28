emil-argos/
├── ARCHITECTURE.md       ← paste this to start any session
├── HANDOFF.md            ← the session continuation protocol  
├── DEV_SETUP.md          ← M4 Mac setup, run this today
├── AGENT.md              ← wiki schema
│
├── specs/                ← one file per subagent, one per build session
│   ├── 00_preprocessor.md
│   ├── 01_validator.md
│   ├── 02_planner.md
│   ├── 03_auditor.md
│   ├── 04_executor.md
│   └── 05_wiki_writer.md
│
├── src/
│   ├── preprocessor/
│   ├── validator/
│   ├── planner/
│   ├── auditor/
│   ├── executor/
│   └── wiki_writer/
│
├── wiki/
│   ├── AGENT.md
│   ├── index.md
│   ├── log.md
│   ├── users/
│   ├── domains/
│   │   ├── lupus/
│   │   └── scrna/
│   └── tools/
│
├── tests/
│   ├── fixtures/
│   │   ├── p1_normalization.json   ← real example, already parsed
│   │   ├── p2_full_pipeline.json
│   │   └── p3_kidney_molecular.json
│   └── test_preprocessor.py
│
├── config/
│   ├── models.yaml      ← model routing
│   ├── hardware.yaml    ← M4 vs Blackwell profiles
│   └── tools.yaml       ← biomni tool subset registry
│
└── devtools/
    ├── setup.sh         ← installs repomix, caveman, qmd, rtk
    └── compress_biomni.sh   ← runs repomix on biomni for Auditor context
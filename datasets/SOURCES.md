# Downloaded Problem Sources

This folder documents raw programming-problem sources downloaded for future LTWYL importers.
The raw archives and extracted folders are intentionally git-ignored:

- `datasets/raw/`
- `datasets/extracted/`

They exist locally after running the download step, but should not be confused with LTWYL's
authored task files under `tasks/`.

## Downloaded Files

| Source | Local raw file | Extracted folder | Count observed | Difficulty labels | License/status |
|---|---|---|---:|---|---|
| Exercism problem specifications | `datasets/raw/exercism_problem_specifications_main.zip` | `datasets/extracted/exercism_problem_specifications_main/problem-specifications-main` | 151 shared exercise specs | Shared specs do not provide track-specific difficulty by themselves | MIT repository/license context; verify per file before redistribution |
| Exercism Python track | `datasets/raw/exercism_python_main.zip` | `datasets/extracted/exercism_python_main/python-main` | 140 practice + 21 concept exercises | 140/140 practice exercises include `difficulty` in `config.json` | MIT license file included |
| Exercism C++ track | `datasets/raw/exercism_cpp_main.zip` | `datasets/extracted/exercism_cpp_main/cpp-main` | 86 practice + 15 concept exercises | 86/86 practice exercises include `difficulty` in `config.json` | MIT license file included |
| MBPP full | `datasets/raw/mbpp.jsonl` | not extracted | 974 JSONL records | No native 1-10 difficulty labels | Hugging Face dataset card lists `cc-by-4.0`; preserve attribution |
| MBPP sanitized | `datasets/raw/sanitized-mbpp.json` | not extracted | 427 records | No native 1-10 difficulty labels | Hugging Face dataset card lists `cc-by-4.0`; preserve attribution |

## Download URLs Used

```text
https://github.com/exercism/problem-specifications/archive/refs/heads/main.zip
https://github.com/exercism/python/archive/refs/heads/main.zip
https://github.com/exercism/cpp/archive/refs/heads/main.zip
https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl
https://raw.githubusercontent.com/google-research/google-research/master/mbpp/sanitized-mbpp.json
https://raw.githubusercontent.com/google-research/google-research/master/mbpp/README.md
```

## Important Notes

- These sources have been downloaded, but they have **not yet been normalized into LTWYL tasks**.
- Exercism Python/C++ practice exercises are the best initial difficulty-labeled source because their track configs include difficulty values.
- MBPP provides many Python tasks with tests, but we must infer or learn difficulty labels.
- Before exposing imported tasks to users, build an importer that stores source name, URL, license, original id, adapted/original status, and citation text on each normalized task.
